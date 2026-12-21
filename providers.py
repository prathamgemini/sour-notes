"""Run-scoped provider clients. No secrets, endpoints or model responses in public configuration."""
import json
import re
from urllib.request import Request, HTTPRedirectHandler, build_opener

CATALOG = {
    'deepseek': ('DeepSeek', ['deepseek-flash', 'deepseek-v4-pro']),
    'gemini': ('Google Gemini', ['gemini-4-neon', 'gemini-4-carbon']),
    'anthropic': ('Anthropic Claude', ['claude-haiku-5-5', 'claude-sonnet-5-5']),
    'groq': ('Groq', ['openai/gpt-oss-20b', 'openai/gpt-oss-120b', 'qwen/qwen3.8-27b']),
    'qwen': ('Alibaba Cloud Qwen', ['qwen4-max']),
    'openai': ('OpenAI', ['gpt-5-mini']),
}
ENDPOINTS = {
    'deepseek': 'https://api.deepseek.com/chat/completions',
    'gemini': 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions',
    'anthropic': 'https://api.anthropic.com/v1/messages',
    'groq': 'https://api.groq.com/openai/v1/chat/completions',
    'qwen': 'https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions',
    'openai': 'https://api.openai.com/v1/chat/completions',
}
REGIONS = {'ap-southeast-1':'Singapore','us-east-1':'Virginia','cn-beijing':'Beijing',
           'cn-hongkong':'Hong Kong','ap-northeast-1':'Tokyo'}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


urlopen = build_opener(NoRedirect()).open


def valid_id(name):
    return (isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/@-]{0,127}', name)
            and not name.lower().startswith(('sk-', 'gsk_', 'aiza', 'https:', 'http:')))


class OutputError(ValueError):
    """Safe to describe without including model output, user content or credentials."""
    def __init__(self,reason):
        self.reason=reason
        super().__init__(reason)


class Client:
    def __init__(self, key, options):
        self.provider = options.get('provider', 'deepseek')
        if not isinstance(self.provider, str) or self.provider not in CATALOG:
            raise ValueError('Choose a supported provider.')
        self.name, models = CATALOG[self.provider]
        self.model = options.get('model', models[0])
        if not valid_id(self.model) or self.model == key:
            raise ValueError('Enter a model ID from the selected provider.')
        self.url = ENDPOINTS[self.provider]
        self.region = None
        if self.provider == 'qwen':
            workspace = options.get('workspace', '')
            self.region = options.get('region', 'ap-southeast-1')
            if not isinstance(workspace,str) or not isinstance(self.region,str) or self.region not in REGIONS:
                raise ValueError('Choose your Alibaba Cloud region.')
            if workspace:
                if not re.fullmatch('[a-z0-9][a-z0-9-]{0,61}[a-z0-9]', workspace) or workspace == key:
                    raise ValueError('Check the Alibaba Cloud workspace ID.')
                self.url = (f'https://{workspace}.{self.region}.maas.aliyuncs.com'
                            '/compatible-mode/v1/chat/completions')
            elif self.region != 'ap-southeast-1':
                raise ValueError('Enter the workspace ID for this region.')
        self._key = key
        self.actual = {}
        self.last = self.model

    @property
    def label(self):
        return self.name + ' · ' + self.last

    def metadata(self):
        return dict(provider=self.name, model=self.model, returned=self.actual, region=self.region)

    def complete(self, stage, instruction, content, limit, timeout):
        headers = {'Content-Type':'application/json'}
        messages = [dict(role='user',content=content)]
        body = dict(model=self.model, messages=messages)
        if self.provider == 'anthropic':
            headers.update({'x-api-key':self._key, 'anthropic-version':'2023-06-01'})
            body.update(system=instruction+' Output a single JSON object without markdown.',max_tokens=limit)
        else:
            headers['Authorization'] = 'Bearer '+self._key
            messages.insert(0,dict(role='system',content=instruction))
            body['response_format'] = {'type':'json_object'}
            if self.provider in ('groq','openai'):
                body['max_completion_tokens'] = limit+2048
                if self.model.startswith(('gpt-5','openai/gpt-oss')):
                    body['reasoning_effort'] = 'low'
            else:
                body['max_tokens'] = limit + (2048 if self.provider=='gemini' else 0)
            if self.provider == 'deepseek':
                body['thinking'] = {'type':'disabled'}
            if self.provider == 'qwen':
                body['enable_thinking'] = False
        req = Request(self.url,json.dumps(body).encode(),headers)
        with urlopen(req,timeout=timeout) as response:
            data=json.load(response)
        if not isinstance(data,dict) or 'error' in data:
            raise OutputError('provider')
        if self.provider=='anthropic':
            text=''.join(b['text'] for b in data.get('content',[]) if b.get('type')=='text')
            truncated=data.get('stop_reason')=='max_tokens'
        else:
            choice=(data.get('choices') or [{}])[0]
            text=(choice.get('message') or {}).get('content')
            truncated=choice.get('finish_reason')=='length'
        if not isinstance(text,str) or not text.strip():
            raise OutputError('truncated' if truncated else 'empty')
        text=re.sub(r'^\s*```(?:json)?\s*|\s*```\s*$', '',text.strip().lstrip('\ufeff'),flags=re.I)
        try:
            parsed=json.loads(text)
        except json.JSONDecodeError:
            raise OutputError('truncated' if truncated else 'json') from None
        if stage=='categories' and isinstance(parsed,list):
            parsed={'categories':parsed}
        if not isinstance(parsed,dict):
            raise OutputError('json')
        reported=data.get('model')
        self.last=self.model
        if valid_id(reported) and reported!=self._key:
            self.last=reported
            models=self.actual.setdefault(stage,[])
            if reported not in models:
                models.append(reported)
        return parsed,data.get('usage') or {}


def client(key):
    # Offline benchmark scripts still pass a plain DeepSeek key.
    return key if isinstance(key,Client) else Client(key,{})

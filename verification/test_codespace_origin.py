"""A forwarded Codespace can write only from its configured exact origin."""
import importlib.util
from pathlib import Path
import shutil
import sys

import pytest
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
ENV={
    'CODESPACES':'true',
    'CODESPACE_NAME':'workshop-example-abc123',
    'GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN':'app.github.dev',
    'WORKSHOP_PORT':'8765',
}
ORIGIN='https://workshop-example-abc123-8765.app.github.dev'

@pytest.fixture
def client(tmp_path,monkeypatch):
    shutil.copytree(ROOT/'checkpoints'/'0',tmp_path/'workspace')
    monkeypatch.setenv('WORKSHOP_ROOT',str(tmp_path))
    for key in ENV:monkeypatch.delenv(key,raising=False)
    old_path=sys.path[:]
    spec=importlib.util.spec_from_file_location('origin_test_server',ROOT/'server.py')
    server=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(server)
    with TestClient(server.app,base_url='http://127.0.0.1:8765') as test_client:
        yield test_client
    sys.path[:]=old_path

def enable_codespace(monkeypatch):
    for key,value in ENV.items():monkeypatch.setenv(key,value)

def post(client,origin,**headers):
    return client.post('/api/session',json={'passenger':'alex'},headers={'Origin':origin,**headers})

def test_local_same_origin_and_non_browser_requests_still_work(client):
    assert post(client,'http://127.0.0.1:8765').status_code==200
    assert client.post('/api/session',json={'passenger':'alex'}).status_code==200
    assert post(client,ORIGIN).status_code==403

def test_exact_current_codespace_origin_can_create_a_session(client,monkeypatch):
    enable_codespace(monkeypatch)
    response=post(client,ORIGIN)
    assert response.status_code==200
    assert response.json()['passenger']=='alex'
    assert response.json()['session']
    assert post(client,'http://127.0.0.1:8765').status_code==200

@pytest.mark.parametrize('origin',[
    'https://other-codespace-8765.app.github.dev',
    'https://workshop-example-abc123-3000.app.github.dev',
    'http://workshop-example-abc123-8765.app.github.dev',
    'https://workshop-example-abc123-8765.app.github.dev.evil.example',
    'https://workshop-example-abc123-8765.evil.example',
    'https://evil.example',
    ORIGIN+'/',
    ORIGIN+'/extra',
    'null',
])
def test_other_origins_are_rejected(client,monkeypatch,origin):
    enable_codespace(monkeypatch)
    assert post(client,origin).status_code==403

def test_forwarded_headers_cannot_expand_allowed_origins(client,monkeypatch):
    enable_codespace(monkeypatch)
    assert post(client,'https://evil.example',**{
        'X-Forwarded-Host':'evil.example','X-Forwarded-Proto':'https',
        'Forwarded':'host=evil.example;proto=https',
    }).status_code==403

@pytest.mark.parametrize(('key','value'),[
    ('CODESPACES','false'),('CODESPACE_NAME',''),
    ('CODESPACE_NAME','../workshop'),('CODESPACE_NAME','workshop.evil'),
    ('CODESPACE_NAME','a'*64),
    ('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','*.github.dev'),
    ('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app.github.dev/extra'),
    ('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app.github.dev:443'),
    ('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app..github.dev'),
    ('WORKSHOP_PORT','0'),('WORKSHOP_PORT','65536'),('WORKSHOP_PORT','8765/extra'),
])
def test_invalid_configuration_does_not_enable_forwarded_origin(client,monkeypatch,key,value):
    enable_codespace(monkeypatch)
    monkeypatch.setenv(key,value)
    assert post(client,ORIGIN).status_code==403
    assert post(client,'http://127.0.0.1:8765').status_code==200

def test_configured_port_and_domain_are_exact(client,monkeypatch):
    enable_codespace(monkeypatch)
    monkeypatch.setenv('WORKSHOP_PORT','9000')
    monkeypatch.setenv('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','forward.example.com')
    assert post(client,'https://workshop-example-abc123-9000.forward.example.com').status_code==200
    assert post(client,ORIGIN).status_code==403


def test_codespaces_proxy_loopback_pair_can_create_session(client,monkeypatch):
    enable_codespace(monkeypatch)
    client.base_url='https://localhost:8765'
    response=post(client,'http://localhost:8765')
    assert response.status_code==200
    assert response.json()['session']

@pytest.mark.parametrize(('base_url','origin'),[
    ('https://localhost:8765','http://localhost:3000'),
    ('https://localhost:3000','http://localhost:3000'),
    ('https://localhost:3000','http://localhost:8765'),
    ('https://127.0.0.1:8765','http://localhost:8765'),
    ('https://localhost:8765','http://127.0.0.1:8765'),
    ('https://evil.example','http://localhost:8765'),
    ('https://localhost:8765','https://evil.example'),
    ('https://localhost:8765','https://other-codespace-8765.app.github.dev'),
    ('https://localhost:8765','http://localhost:8765/'),
])
def test_loopback_exception_rejects_other_pairs(client,monkeypatch,base_url,origin):
    enable_codespace(monkeypatch)
    client.base_url=base_url
    assert post(client,origin).status_code==403

@pytest.mark.parametrize(('key','value'),[
    ('CODESPACES','false'),('CODESPACE_NAME',''),
    ('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','*.github.dev'),
    ('WORKSHOP_PORT','3000'),
])
def test_loopback_exception_requires_valid_matching_codespace_configuration(client,monkeypatch,key,value):
    enable_codespace(monkeypatch)
    monkeypatch.setenv(key,value)
    client.base_url='https://localhost:8765'
    assert post(client,'http://localhost:8765').status_code==403

def test_loopback_exception_is_disabled_outside_codespaces(client):
    client.base_url='https://localhost:8765'
    assert post(client,'http://localhost:8765').status_code==403

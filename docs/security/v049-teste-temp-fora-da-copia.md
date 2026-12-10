---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-fora-da-copia
commit: 7e64b338c4e1d58e89ad70f6c50523184f73624e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049-teste-temp-fora-da-copia

Escopo: E1.1103, PR 1349, código no head 7e64b338 (delta desde a base 9fb03eb3: `tests/modelo_git.py`, `tests/test_hooks.py`, `tests/test_forge.py`, `tests/test_teste_temp_fora_da_copia.py`, `tests/mutantes/v049-teste-temp-fora-da-copia.json`, fragmento de changelog). Revisão estática em cópia própria.

## Gatilhos
Gatilhos: teste de controle de hook (`tests/test_hooks.py`), suporte de teste compartilhado (`tests/modelo_git.py`).

## Resumo
- Escrita em lugar indevido: não. `pasta_temporaria` (`tests/modelo_git.py:36-38`) usa `tempfile.mkdtemp` com `dir=`, que cria pasta de nome aleatório, exclusiva e modo 0700; nas bases compartilhadas (`/tmp`, `/var/tmp`) isso evita corrida de link simbólico e captura por outro usuário, como já fazia o `mkdtemp` sem `dir`. A base (`tests/modelo_git.py:24-33`) resolve links antes de comparar, recusa a própria cópia e qualquer subpasta dela (provado por `test_a1`, `test_a2`, `test_a4` com link para a cópia) e só aceita pasta gravável por `os.access`; sem base válida, falha com motivo, sem cair em `/`.
- Teste de controle mais fraco: não. As 12 trocas em `tests/test_hooks.py` e `tests/test_forge.py` mudam só onde nasce a pasta; nenhuma asserção, política, lista ou limite muda (diff lido linha a linha). A limpeza (`addCleanup(shutil.rmtree, ...)`, `atexit`) segue igual.
- Regra afrouxada: nenhuma. Nada em `invariantes`, hooks, `conformidade.json`, regras ou workflows foi tocado.
- Último recurso (pasta acima da cópia): só entra quando TMPDIR, `/tmp` e `/var/tmp` estão dentro da cópia ou sem escrita; não suja outro repositório no estado atual (ver A1), e o teste de controle sensível a essa posição fica vermelho, não verde por engano (falha fechada).

## Achados
- A1 (recomendado) tests/modelo_git.py:29 · não explorável: o último recurso cai em ~/.forge-contrib/wt, dentro do repositório de contribuição (ignorado lá por /*); test_raiz_de_estado_no_clone_do_forge fica vermelho com TMPDIR na raiz (falha fechada). Cartão: pular a pasta acima quando ela está num repositório ou em ~/.forge-contrib.

## Sondas

## Detalhe dos achados
A1 · evidência: `tests/modelo_git.py:29` (candidata final `raiz.parent`). Sonda na cópia própria: com `TMPDIR=<raiz da cópia>`, `pasta_temporaria_base()` devolveu `/workspaces/.forge-contrib/wt` (o sandbox nega escrita em `/tmp` e `/var/tmp`); `git -C /workspaces/.forge-contrib/wt rev-parse --show-toplevel` devolve `/workspaces/.forge-contrib` (repositório), e `git check-ignore -v wt/forge-hook-teste` casa `.gitignore:3:/*`, então a pasta não aparece no status de lá. Com o mesmo TMPDIR, `tests.test_hooks.Hooks.test_raiz_de_estado_no_clone_do_forge` falha em `tests/test_hooks.py:1760` (`sessao_vigiada` devolve verdadeiro porque a pasta corrente fica dentro de `~/.forge-contrib`); sem o TMPDIR na raiz, passa. Antes desta mudança, o mesmo cenário punha a pasta dentro da própria cópia (também em `~/.forge-contrib`), então não é regressão. Caminho de ataque: nenhum (sem atacante; é robustez do suporte de teste, e o efeito é teste vermelho, não verde). Severidade: informativa. Correção mínima: na candidata final, recusar pasta que esteja num repositório git (subida por `.git`) ou dentro de `~/.forge-contrib`, e falhar com motivo nesse caso. Esforço: P. Dono: o autor da branch (cartão no quadro, segue para o próximo passo de TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes rodados um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_teste_temp_fora_da_copia` (9 testes, OK) e `tests.test_hooks.Hooks.test_raiz_de_estado_no_clone_do_forge` (OK; vermelho só sob a sonda do A1). Suíte inteira: CI do PR 1349 no head, com todos os checks verdes, menos o que espera este parecer. Ferramentas de varredura não se aplicam ao delta (só testes, sem dependência nem segredo).

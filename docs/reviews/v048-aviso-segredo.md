---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-aviso-segredo
commit: c8501e289d93bf2fcacd8400c218a749c5d7d18c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.888, PR #1078, BP10-HIGIENE-SEGREDO item 21, E14.835)

## Rodada 1 (completa, head c8501e28)

- ci: c8501e289d93bf2fcacd8400c218a749c5d7d18c verde (`gh pr checks 1078`: suíte partes 1 a 5, instalação, bateria passos, python 3.14 e verificações longas, catraca (conferência), teto de pulados e árvore já provada em pass; `bateria (espera parecer)` pendente, à espera dos pareceres)

## O que conferi
- Diff contra a develop (`e83f6403...c8501e28`): 13 arquivos, 6 commits (1 `feat`, 5 `test`), Conventional Commits em português.
- Tamanho (H1): 50 linhas em `hooks/aviso_segredo.py` e 10 em `hooks/hooks.json`; um comportamento só, abaixo do teto.
- ADR 0003, item 1: saída só `systemMessage` com código 0, sem `additionalContext` nem `decision`, como o `decisao`, o `doutor` e o `vigia`; o stdout em JSON não vira contexto no `UserPromptSubmit`. Item 3 (só em projeto do Forge) e item 4 (erro interno sai 0 e vai ao erros.log) cumpridos; o erro sobe como `RuntimeError("achados: <tipo>") from None`, e o `registrar_erro` do `_comum` grava só `tipo: texto` desse erro, sem o valor da chave.
- `tests/test_hooks.py` e `tests/test_doutor.py`: as listas fixas do `UserPromptSubmit` ganham o `aviso_segredo.py`; o hook não injeta contexto, por isso não é afrouxamento da emenda "ordens em vigor" (a catraca concorda). O formato da saída fica provado no teste próprio (`assertAvisa`, chave única `systemMessage`).
- Sem mecanismo duplicado: nenhuma outra branch ou PR aberto com o mesmo hook (`git ls-remote`, `gh pr list`).
- Testes afetados, rodados no head: `tests.test_hook_aviso_segredo`, `tests.test_hooks.Hooks.test_hooks_json`, `tests.test_doutor.HookDoutor`: 29 testes OK.
- Mutantes: `bin/forge-mutante --processos 1` nas duas specs: M1 a M11 morreram. `--cobertura --base e83f6403`: as linhas de guarda 32, 37, 39, 45 e 49 cobertas; `hooks/hooks.json` sai "não coberto" na cobertura de guardas, mas o registro tem o M11 declarado e morto pelo `test_hooks_json`.
- Custo das regex (sonda no teto de 100 mil caracteres, entradas adversas: o prefixo de chave da OpenAI com segmentos e repetido, o prefixo de token fino do GitHub repetido, `-----BEGIN` com palavras, só hífens): de 5 a 39 ms, sem retrocesso catastrófico.

## Achados
- A1 (recomendado) hooks/aviso_segredo.py:22 · o prefixo de chave da OpenAI seguido de palavras com hífen dá aviso de chave de API (reproduzido). Só aviso falso, sem bloqueio; exigir ao menos um dígito ou um trecho final sem hífen de 20+ caracteres reduziria o ruído. Cartão depois do merge.
- A2 (recomendado) tests/test_hook_aviso_segredo.py:4 · a docstring diz que nenhuma forma de chave fica no repositório, mas `tests/hooks/aviso_segredo/erro-interno.json:11` e `sem-forge-versao.json:8` trazem a chave de exemplo pública da AWS (marcada `forge:exemplo`); alinhar o texto à exceção.

## Sondas

## Parecer
Aprovado. O hook faz o que a E14.835 pede (avisa o usuário com o tipo da chave, nunca o valor, nunca bloqueia, sem rede e sem gravar), segue a ADR 0003 nos itens 1, 3 e 4, cada guarda tem mutante morto por teste de comportamento e o CI do head está verde. A1 e A2 são recomendados e viram cartão depois do merge.

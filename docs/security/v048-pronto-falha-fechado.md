---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pronto-falha-fechado
commit: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1175, pronto rápido falha fechado e nome com hífen, PR #1114)

1ª rodada. Base e38e7371, head e64c40c9. Delta: a linha `Pronto rápido` e a nota de `stacks/python/pronto.md:7-9` e `stacks/node-react/pronto.md:7-9`, os testes (`tests/test_prepush_k152.py`, classe `ProntoFalhaFechado`; `tests/test_forge.py`), o mutante e o fragmento do changelog. Conserta A1 e A2 do parecer do #1106 (`docs/security/v048-prepush-local-so-o-que-mudou.md`). O comando segue chegando ao projeto pelo `bin/forge-init:63` e rodando em `templates/projeto/.githooks/pre-push.local:19` (`bash -c`), que não mudam.

- ci: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5 verde

## Gatilhos
Gatilhos: guarda do envio local nos projetos (pronto rápido do `pre-push.local` gerado pelo modelo).

## O que foi atacado
Sondas locais, num repositório descartável em `$TMPDIR/sonda1175` (apagado ao fim), com o comando extraído de cada `pronto.md` pelo mesmo `sed` de `bin/forge-init:63`, rodado por `bash -c` como em `pre-push.local:19`, ferramentas falsas que anotam cada argumento e um `git` falso na frente do PATH.
- A1 do #1106 (falha aberta), resolvido: `git` que sai 128 em todo `diff` dá `rc=128` nas duas stacks, nenhuma ferramenta chamada (o `git diff ... >/dev/null` de abertura sai pelo `set -e`).
- A2 do #1106 (nome que começa com `-`), resolvido: `-x.py`, `--write.py`, `--config-file=m.py` chegam como `./-x.py`, `./--write.py`, `./--config-file=m.py`; `--write` e o nome só `--` chegam à formatação como `./--write` e `./--`.
- Injeção por nome (`src/$(touch PWNED).py`, `src/;touch PWNED2;.py`): não executa, nenhum `PWNED` criado; a lista só sofre separação por espaço e curinga, sem nova avaliação.
- Testes da classe (`python3 -m unittest tests.test_prepush_k152`): 21 testes, OK.

## Achados
- A3 (recomendado) stacks/node-react/pronto.md:7 · não explorável: quem põe o arquivo na branch já edita pre-push.local e a configuração. Nome com espaço seguido de `-` ainda vira opção: `x --write y` chega à formatação como `./x --write y` (S4); `-- --exit-zero.py` também (S6). Corrigir: `IFS` só quebra de linha

## Sondas

## Detalhe dos achados
A3. Evidência: `stacks/node-react/pronto.md:7` e `stacks/python/pronto.md:7`; o `--line-prefix=./` prefixa só o começo de cada linha, e a lista é separada em palavras por espaço. Sonda S4 (node-react, `$TMPDIR/sonda1175/r4`): arquivos `x --write y` e `src/a.ts`; a formatação recebeu `--check --ignore-unknown ./src/a.ts ./x --write y`. S6 (python, `r6`): `-- --exit-zero.py` chega ao lint como `./--` e `--exit-zero.py` (este, sem prefixo, ainda é opção desconhecida que a ferramenta recusa). S7 (`r7`): `a --config=lint.select=[] b.py` chega ao lint e à formatação como `./a`, `--config=lint.select=[]`, `b.py`; com `a` e `b.py` também commitados, a opção desliga as regras do lint e as duas ferramentas a aceitam (comportamento da ferramenta real pela documentação, não executado: falta no PATH). Sem os pedaços existentes, a ferramenta falha no caminho inexistente (falha fechada). Caminho de ataque: o mesmo do A2 do #1106: quem consegue pôr esse nome na branch já pode editar `.githooks/pre-push.local` ou a configuração da ferramenta, e o CI roda o pronto completo; sem fronteira atravessada. Severidade informativa. A nota diz que nome com espaço não é suportado, mas não que ele ainda injeta opção. Correção mínima: abrir o comando com `set -ef; IFS=$'\n';` (quebra só por linha, sem curinga; o `git` já cita entre aspas o nome com quebra de linha), o que também faz nome com espaço chegar inteiro, ou ao menos dizer na nota que nome com espaço seguido de `-` ainda vira opção. Esforço P. Dono: devops-engineer (autor do PR).

Informativo, sem achado (resíduo de A1): a guarda de abertura cobre a falha persistente do `git diff`. Com `git` falso que falha só a partir da 2ª chamada de `diff` (`f-python`, `f-node-react`), sai `rc=0` sem lint nem formatação (na node-react, só a de tipos). As chamadas seguintes leem as mesmas duas árvores só pelos nomes, então só falha transitória do ambiente (recurso esgotado) produz isso; nenhum ator a provoca sem já controlar o PATH ou o git de quem envia. Se o autor quiser fechar, basta guardar cada lista numa variável sob `set -e` antes dos testes.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática do delta, sondas locais com ferramentas falsas e `git` falso (S1 a S7, falha do `diff` sempre e só da 2ª chamada) e os testes da classe nova. Lacuna: as ferramentas reais da stack e o varredor de segredos não estão no PATH desta estação (o delta não tem credencial, conferido a olho).

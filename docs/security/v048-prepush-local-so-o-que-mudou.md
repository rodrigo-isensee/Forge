---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-local-so-o-que-mudou
commit: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1109, pronto rápido só dos mudados, PR #1106)

1ª rodada. Base df18e74d, head 631b5ce5. Delta: a linha `Pronto rápido` e a nota nova de `stacks/python/pronto.md:7-9` e `stacks/node-react/pronto.md:7-9`, os testes (`tests/test_prepush_k152.py`, classe `PrePushLocalSoMudados`; `tests/test_forge.py:1498,1534,1562`), o mutante e o fragmento do changelog. O gancho do modelo (`templates/projeto/.githooks/pre-push` e `pre-push.local`) não muda; o comando chega a ele pelo `bin/forge-init` e roda em `templates/projeto/.githooks/pre-push.local:19` (`bash -c "$rapido"`, na raiz do projeto). Não havia parecer de segurança anterior nesta branch.

- ci: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785 verde

## Gatilhos
Gatilhos: guarda do envio local nos projetos (pronto rápido do `pre-push.local` gerado pelo modelo).

## O que foi atacado
Sonda própria: o comando extraído de cada `pronto.md` pelo mesmo `sed` do `bin/forge-init`, rodado como em `templates/projeto/.githooks/pre-push.local:19` (`bash -c`) num repositório descartável, com ferramentas falsas que anotam cada argumento.
- Injeção de comando por nome de arquivo (`src/$(touch PWNED).py`, `src/;touch PWNED2;.py`): não executa. A lista vem de substituição de comando sem `eval`; só há separação por espaço e expansão de curinga, nunca nova avaliação. Nenhum arquivo `PWNED` criado.
- Nome com espaço: vira dois argumentos inexistentes e a ferramenta falha (falha fechada, documentada na nota).
- Curinga literal (`src/*.py`): expande para mais arquivos; confere mais, não menos.
- Só apagou (código ou renomeado para fora da extensão): a lista vazia com `--diff-filter=D` não vazia leva à ferramenta sem arquivo, a pasta inteira. Renomeado dentro da extensão: o nome novo entra na lista.
- Sem `origin/develop`: o `merge-base` falha, a árvore vazia entra no lugar e a lista é o repositório inteiro.
- Reprovação: `set -e` sai na ferramenta que é o último elo de um `&&`; o envio é barrado (`rc=1`).
- `color.ui=always` no git do usuário: a lista sai sem cor.
- Testes da classe nova (`python3 -m unittest tests.test_prepush_k152`): 15 testes, OK.

## Achados
- A1 (recomendado) stacks/python/pronto.md:7 · falha aberta: se `git diff` falha, todo `[ -n "$(git diff ...)" ]` dá falso, nenhuma ferramenta roda e o comando sai 0 (S12); no node-react só a de tipos roda (S15). Corrigir: primeiro trecho `git diff --name-only <base> HEAD >/dev/null;`, que sob `set -e` barra
- A2 (recomendado) stacks/node-react/pronto.md:7 · não explorável: quem põe arquivo na raiz já edita o pre-push.local e a configuração. Nome que começa com `-` vira opção: um arquivo `--write` troca a conferência de formatação por escrita (S13). Corrigir: `--line-prefix=./` em cada `git diff` que alimenta ferramenta

## Sondas

## Detalhe dos achados
A1. Evidência: `stacks/python/pronto.md:7` e `stacks/node-react/pronto.md:7`; todos os testes de lista estão dentro de `[ ]`, e o `set -e` não sai em falha de substituição de comando dentro de teste. Sonda S12: `git` falso na frente do PATH que sai 128 só em `diff`, com um `.py` mudado; esperado: barrar; obtido: `rc=0` e nenhuma chamada à ferramenta (S15, node-react: só a de tipos). O próprio gancho declara "sem base clara, ou qualquer dúvida, roda tudo" (`templates/projeto/.githooks/pre-push:58-61`); aqui a dúvida pula tudo. Caminho de ataque: nenhum ator ganha algo (o gatilho é o git falhar no gancho com o envio funcionando: cópia parcial sem objeto, configuração quebrada); por isso é recomendação, sem `não explorável` por ser falha aberta de guarda. Severidade baixa. Correção mínima: abrir o comando com `set -e; git diff --name-only "$(git merge-base HEAD origin/develop 2>/dev/null || git hash-object -t tree /dev/null)" HEAD >/dev/null;` nas duas stacks (o programa do trecho é o `git`, que já está no PATH de quem envia). Esforço P. Dono: devops-engineer (autor do PR).

A2. Evidência: `stacks/node-react/pronto.md:7` (a lista da formatação não tem filtro de extensão, então qualquer arquivo da raiz entra) e `stacks/python/pronto.md:7` (lint e formatação recebem `.py` da raiz; a de tipos só `src/`, sem risco). Sonda S13: arquivos `--write` e `src/a.ts` mudados; a ferramenta de formatação recebeu `--check --ignore-unknown --write src/a.ts`: a conferência vira reescrita da cópia de trabalho e o commit enviado segue sem formatação. Na python, `-x.py` e `--config-file=m.py` chegam ao lint como opções (S1), que a ferramenta recusa (falha fechada). Caminho de ataque: quem consegue pôr um arquivo assim na branch já pode editar `.githooks/pre-push.local` (roda da cópia de trabalho) ou a configuração da ferramenta; sem fronteira atravessada, e o CI roda o pronto completo. Severidade informativa. Correção mínima: `--line-prefix=./` em cada `git diff --name-only` cujo resultado vai como argumento (os da lista, não os de `[ -n ]`/`[ -z ]`), o que neutraliza o `-` inicial sem depender de `--` em cada ferramenta (conferido: `./src/a.py`). Esforço P. Dono: devops-engineer.

Ao tech-lead (funcional, não segurança): o `git diff` cita entre aspas, com escape octal, nome com acento ou aspas (`core.quotePath`), e a ferramenta recebe um caminho que não existe (S3, S13 `"docs-decis\303\243o.md"`): envio misto com um `.md` acentuado na node-react é barrado em falso. `git -c core.quotePath=false diff ...` resolve o acento; a nota hoje só cita o espaço.

Cartão fora do delta (dono: devops-engineer, gancho do modelo): a lista sai de `HEAD`, não das refs enviadas que o `pre-push` lê. Com `HEAD` na base e envio de outra branch com código (S9), nenhuma ferramenta roda e sai 0. Antes do PR, o lint da pasta inteira também conferia a cópia de trabalho de `HEAD`, não a ref enviada; não é regressão deste PR.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática do delta e do gancho, sonda local com ferramentas falsas (S1, S3, S4, S9, S12, S13, S15) e os testes da classe nova. Lacuna: as ferramentas reais da stack e o varredor de segredos não estão no PATH desta estação (o delta não tem credencial, conferido a olho); o comportamento de cada ferramenta com `--write` e opção desconhecida vem da documentação dela.

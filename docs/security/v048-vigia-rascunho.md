---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: 9d02425e10df2df95f6bc4607d87284ae0519ce0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048, o vigia por comando (E14.1503)

Escopo: `bin/forge-vigia` (E14.1495) no head 9d02425e, contra os 20 ataques de `docs/security/vigia-ataques-0312.md` (E14.1485, na raiz do Jarvis; ataques antes do código, ordem do dono de 03/12).

ci: sem PR para a branch no head 9d02425e; a suíte inteira fica para o CI do PR, não afirmo CI verde. Rodei `python3 -m unittest tests.test_forge_vigia`: 31 testes, OK (124 s).

## Gatilhos
Gatilhos: controle que escreve no GitHub com o token do time (`gh pr ready --undo`), entrada não confiável do GitHub lida e relatada a um modelo.

## Resumo
A escrita está fechada: um só `argv` de escrita com `--undo` fixo e número inteiro (B1, B6; `bin/forge-vigia:38-42`), sem fork e na conta dona (A6; `:45-52`), só `develop` com aviso nas outras bases (B2; `:89-92`), releitura de head, base, estado e reprovado antes de escrever (D1, D2; `:75-79`, `:104-108`), veredito só do `forge_pareceres.vigentes` (A1 a A4), sem rótulo, título, corpo nem arquivo da branch (A3, A5, A7), saída em forma fechada (B5) e prazo total com o filho morto (C3). Uma lacuna bloqueia: C2.

## Achados
- A1 (bloqueante) bin/forge-vigia:84 · C2 não cumprido: a lista não filtra fork e conta os PRs de fork no teto de 100; qualquer conta abre 99 PRs de fork e o vigia dá fim=erro em toda volta, sem voltar a rascunho o reprovado do time (S1). O teste do C2 usa 90 forks, não os 300/250 da spec.
- A2 (recomendado) bin/forge-vigia:40 · não explorável: a escrita tira `GH_REPO` e as leituras (`fp.gh`) o seguem; com `GH_REPO` certo e o padrão do `gh` noutro remoto da cópia, lê um repositório e escreve no outro. Passe `-R <host>/<dono>/<repo>` do `origin` em todas as chamadas.

## Sondas
- S1 · harness de tests/test_forge_vigia.py: montar(prs=[pr(7) reprovado vigente] + 99 PRs isCrossRepository=True de f0..f98); rodar() · espera: rc=0, rascunho pr=7, uma escrita · obtido: rc=2, ['fim=erro'], escritas=[]

## Detalhe dos achados
**A1.** Evidência: `bin/forge-vigia:84-86` (`gh pr list --state open --limit 100` sem filtro; `len(prs) >= TETO_PRS` vira Recusa antes do filtro `do_time` de `:88`); teste `tests/test_forge_vigia.py:440` (`test_c2_chamadas_nao_crescem_com_os_prs_de_fork`) com 90 forks, abaixo do teto. Caminho: o repositório é público; uma conta qualquer abre 99 PRs de fork (qualquer base); toda conferência do Jarvis dá `fim=erro` e nenhum PR do time volta a rascunho enquanto eles estiverem abertos. Ganho: cala o controle (negação de serviço do vigia; a escrita segue fechada, o portão de merge não muda). Severidade: baixa (disponibilidade de um controle). Correção mínima: o teto de PRs lidos deixa de contar fork. Ou a consulta já filtra base e repositório como pede o C2 (consulta em lote, GraphQL ou busca com `base:develop`/`base:homolog`/`base:main` e o dono do head), ou a leitura vai a um teto alto fixo (ex.: `--limit 1000`, ainda `fim=erro` se cheio) e o teto que conta é o `TETO_COM_PARECER`, já aplicado aos PRs do time. Teste: o da spec, 300 PRs com 250 de fork e o PR 7 reprovado: uma escrita, `fim=ok`, chamadas abaixo do teto fixo. Esforço P. Dono: devops-engineer.

**A2.** Evidência: `bin/forge-vigia:40` tira `GH_REPO` só da escrita; `bin/forge_pareceres.py:114-123` (`gh`) herda o ambiente, usado em `bin/forge-vigia:77` e `:84`. Caminho: só com configuração local (o `GH_REPO` apontando o `origin` e um `gh repo set-default` noutro remoto da mesma cópia); nenhum terceiro chega lá, daí `não explorável:`. O `pr_aberto` de `vigentes` confere a URL contra o `origin`, e por isso `GH_REPO` errado dá Recusa, não escrita errada. Correção mínima: o repositório do `origin` (`fp.repositorio_do_remoto`) vai como `-R` em leitura e escrita. Esforço P. Dono: devops-engineer.

Mitigações conferidas (ID do documento de ataques, evidência, teste): A1 `vigentes` com conta dona e registro, `:72`, `test_a1_*` (`:220`, `:229`); A2 lista fechada de contextos, `test_a2_*` (`:234`); A3 arquivo da branch não lido, `test_a3_*` (`:242`); A4 mais novo na história do head, `test_a4_*` (`:247`); A5 rótulo fora dos campos, `CAMPOS` `:27`, `test_a5_*` (`:263`); A6 `:48-49`, `test_a6_*` (`:273`); A7 `:55-59`, `test_a7_*` (`:281`, `:290`); A8 `forge-status --agentes` só leitura, ilegível = sem agente, `:62-67`, `test_a8_*` (`:294`); B1 `:41`, `test_b1_*` (`:318`), `test_c1_o_vigia_nao_edita_*` (`:429`); B2 `:90-92`, `test_b2_*` (`:328`); B3 `:50`, `:78`, `test_b3_*` (`:335`); B4 `:85`, `:127`, `test_b4_*` (`:348`, `:360`, `:366`); B5 forma fechada `:91`, `:101`, `:106-108`, `test_b5_*` (`:371`); B6 `BRANCH` `:31`, `int(n)` `:41`, `test_b6_*` (`:381`, `:396`, `:404`); C1 `test_c1_nenhum_workflow_*` (`:413`); C3 `:119-122`, `test_c3_*` (`:451`, `:461`); D1 `:105`, `test_d1_*` (`:468`, `:474`); D2 `:78`, `test_d2_*` (`:481`); D3 `test_d3_*` (`:494`). A linha de `skills/briefs-e-conferencia/autor-ate-o-merge.md` só manda rodar o vigia e ler a saída: sem efeito de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fora do escopo, como no documento de ataques: o escopo do token e o status forjado por quem já escreve no repositório. Ferramentas: leitura estática, a suíte do vigia e a sonda S1 (harness do próprio teste, `gh` falso, sem rede). Ausentes no ambiente (lacuna, não instaladas): gitleaks, semgrep, zizmor, actionlint; o diff não toca workflow nem segredo.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-2
commit: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1489, sobreviventes do CI diário, corte 2, E1.2194)

1ª rodada, head a94cb158, dois commits sobre a base 47d59984. Diff inteiro lido: 65 linhas em 7 arquivos, só testes (`tests/test_governanca.py`, `tests/evals/test_placar.py`, `tests/test_testes_tocados.py`, `tests/test_vigiar_ci.py`), duas specs de mutação (`tests/mutantes/v0457-testes-mapa.json`, `tests/mutantes/v049-verde-conta-vigia-3.json`, só um nome de teste a mais em `testes`, sem mudar `de` nem `para`) e o fragmento do changelog. Nenhum código de produção, workflow ou hook muda. CI do head (run 49387448175, headSha a94cb158): suíte 1 a 10, instalação, bateria, catraca, mutação das duas specs do diff e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.

- ci: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8 verde

## Gatilhos
Gatilhos: testes novos que rodam git num repositório temporário e leem pastas da casa do usuário (transcritos) e logs de recusa do diretório comum do git

## Achados

## Sondas

## Detalhe dos achados
**Os testes novos não leem a casa da máquina.** O teste de transcritos (`tests/test_governanca.py:436`) troca `Path.home` por `self.tmp / "casa"` (`:441`) antes de toda chamada a `transcritos_da_raiz` (`bin/forge_governanca.py:518-522`, que só consulta `Path.home()`); a pasta é criada dentro do temporário, e o `mock.patch.object` restaura o método ao sair do bloco. O teste do placar (`tests/evals/test_placar.py:279`) roda a ferramenta com `HOME` no temporário (`:48`) e `--evals` numa pasta do temporário; o do vigia (`tests/test_vigiar_ci.py:209`) roda com `HOME`, `PATH` e o `gh` falso montados no temporário (`:95`), em modo `-I`, sem rede; o do mapa de testes (`tests/test_testes_tocados.py:388`) só lê specs gravadas num `TemporaryDirectory`; o de tokens (`tests/test_governanca.py:446`) é função pura.

**O git roda só no ambiente do ponto único.** O único `git` novo do diff é o `git init` de `tests/test_governanca.py:425`, com `env=sem_manutencao()` (`tests/ambiente_git.py:25`), sobre `self.tmp` (`mkdtemp`, `:412`), que o `tests.test_ambiente_git` confere (verde localmente). O `rev-parse --git-common-dir` que `arquivos_de_recusas` faz por `git()` (`bin/forge_governanca.py:186-193`) é leitura, sem as `GIT_*` herdadas e com prazo, e roda dentro do repositório recém-criado, então o `recusas.log` lido é o do temporário. A metade "fora do git" (`:432-434`) cria a pasta com `mkdtemp` e troca `G.git` por um código de saída 128: se o temporário da máquina estiver dentro de um clone, o teste não sobe até o `recusas.log` real dele. Observado, sem achado: o `init` herda as `GIT_*` do chamador (é `sem_manutencao`, não `sem_git_herdado`), o mesmo padrão já usado no arquivo (`:61`, `:240`); o pre-push limpa `GIT_DIR` e afins antes da suíte (`.githooks/pre-push:207`) e o CI não as exporta, então não há caminho realista até o repositório real.

**Specs de mutação.** As duas specs só acrescentam o teste novo à lista `testes` de mutantes já existentes; o job de mutação das specs do diff está verde no head, e o teste novo mata o mutante que a spec declara. Nada de entrada nova chega a um controle.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das funções sob teste no head, execução local dos seis testes novos e de `tests.test_ambiente_git` (29 testes, OK), conferência do CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 8c982feae25cd3fcf336aeffd376fa6a709dd5a5
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1319, PR 2033 (rascunho no primeiro commit)

Lido: o diff inteiro de `01d3db6d1c4901a9d2d702d1fcd9833e11b581e0` a `8c982feae25cd3fcf336aeffd376fa6a709dd5a5` (7 arquivos).

CI do head: vermelho. Falharam as partes 2, 3 e 6 da suíte e, por elas, a `bateria`. As três falhas vêm deste diff e estão nos achados A1 a A3.

Gatilhos: nenhum da lista; revisão pedida pelo brief, porque a ferramenta decide quando o PR é aberto e quando a revisão começa.

afrouxamento real: não. As conferências adiadas na abertura rodam todas no `--revisao`, e o que barra o envio e o merge não mudou.

## Achados
- A1 (bloqueante) agents/tech-lead.md:17 · a cláusula do modelo "no repositório do próprio Forge, em ..." foi encurtada e `tests/test_modelos_citados.py` reprova em 2 testes (CI, parte 2; reproduzido). Correção: devolver o texto da base nessa frase.
- A2 (bloqueante) tests/test_abrir_pr_primeiro_commit.py:20 · o git do teste novo roda com ambiente que a leitura estática não aceita; `tests/test_ambiente_git.py:377` reprova (CI, parte 6; reproduzido). Correção: importar `sem_manutencao` e usar `env=sem_manutencao(self.env)`.
- A3 (bloqueante) agents/tech-lead.md:26 · "Antes do push" virou "Antes do `--revisao`" e `tests/test_forge.py:7967` reprova (CI, parte 3; reproduzido). Correção: "Antes do push do `--revisao`, o autor roda", sem mexer no teste.
- A4 (recomendado) bin/forge-abrir-pr:329 · o sha da marca é relido no fim: se o HEAD muda e é enviado durante a conferência, a marca cita um commit não conferido (reproduzido). Correção: guardar o HEAD antes das conferências, recusar se mudou e escrever o guardado.

## Sondas

## Detalhe dos achados
**A1, A2 e A3** são defeitos de suíte, sem caminho de ataque; bloqueiam porque o merge exige o CI verde. Esforço P, dono `tech-lead`. As três correções foram conferidas em memória contra as asserções que falham e as atendem; a cópia não foi mudada. Elas somam 52 caracteres a `agents/tech-lead.md`, que o diff deixou com 1 a menos que a base: confira o tamanho do arquivo ao corrigir.

**A4**, severidade baixa. A marca só libera o começo da revisão; o merge segue preso aos pareceres e ao CI do head. Esforço P, dono `tech-lead`; pede um teste em que o HEAD muda no meio da conferência.

O que foi conferido e está certo:

- **Segredo e caminho pessoal no primeiro commit.** Seguem barrados antes do envio, como na base: a varredura é do `.githooks/pre-push:212` e `:374`, que o diff não toca. O `--primeiro-commit` ainda exige que o remoto já tenha o HEAD (`bin/forge-abrir-pr:321`), logo a abertura vem sempre depois do envio. As conferências adiadas não procuram segredo pessoal, e o texto do corpo não era varrido na base: nada mudou nisso.
- **A marca não é prova.** Fora a própria ferramenta, que a escreve e troca, nenhum arquivo de `bin/`, `hooks/`, `scripts/` ou `.github/` a lê; a skill a usa só para começar a revisão. `bin/forge-check`, `bin/forge-fechar`, os hooks e o CI estão intocados: o merge exige o mesmo de antes.
- **Título e corpo.** O título vai como argumento separado, sem interpretador de comandos, e o corpo vai pela entrada padrão. Sonda com metacaracteres no título: nada executou. A linha da ferramenta fica sempre no topo do corpo.
- **Conferências adiadas.** Mutantes, catraca `regras` e catraca `pr-texto` rodam no `--revisao`, antes de o PR ser editado; o CI repete a catraca nos dois modos (`.github/workflows/catraca.yml`) e a mutação das specs do diff (`.github/workflows/ci.yml`). Brief, remoto e conflito valem nos dois tempos.
- **Rascunho.** Nenhum dos dois tempos tira o PR do rascunho.
- **Espera de PR.** O trecho cortado do agente segue na skill `esperar-estado`.

Testes rodados nesta cópia: `tests/test_abrir_pr_primeiro_commit.py`, todos passaram; os quatro testes citados em A1 a A3, vermelhos como no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `scripts/verificar-contribuicao.sh` sobre o diff (sem achado), sondas locais com o `gh` falso da suíte, `gh pr checks` e as anotações do CI.

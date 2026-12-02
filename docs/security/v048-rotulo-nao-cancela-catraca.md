---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: 8a7b1fef76a3ff569dcbe0b00e5bc8dfd3773a18
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1336, PR 1133, rótulo não cancela a Catraca)

Escopo: só o diff `81ac7f1a..8a7b1fef` (`.github/workflows/catraca.yml`, o teste novo, o mutante e o fragmento do changelog).
CI: `gh pr checks 1133` no head 8a7b1fef, todos os jobs `pass` (`catraca (conferência)` pass; `catraca (espera rótulo)` pass; suíte 1/10 a 10/10 pass). Rodei o teste novo (`tests.test_catraca_rotulo_nao_cancela`, 6 OK).

## Gatilhos
Gatilhos: workflow de CI, check exigido da conformidade (catraca, rótulo do dono, ADR 0008)

## Achados
- A1 (bloqueante) .github/workflows/catraca.yml:17 · a rodada de rótulo deixou de ser cancelada por evento posterior do mesmo head: rodada velha (labeled, payload antigo de título/corpo) termina depois do unlabeled/edited e o `catraca` verde dela vale; antes, o cancel a invalidava (falha aberta)

## Sondas

## Detalhe dos achados
**A1.** Evidência: `.github/workflows/catraca.yml:17-18` (grupo por `run_id` e `cancel-in-progress: false` na rodada de rótulo), `:62-63` (a espera lê o último `catraca` do head uma vez, no meio da conferência), `:73` (o nome do agregador só existe depois da conferência, então o check-run dele nasce tarde), `tests/catraca.py:1665` (o rótulo é lido da API de eventos uma vez, no início da regra) e `:2580`/`:2620` (corpo e título vêm do payload do evento, congelados na hora do evento).

Caminho de ataque (1, rótulo tirado): o dono põe `afrouxa-regra` (rodada L). L lê os eventos (rótulo presente) e segue rodando. O rótulo sai (o próprio dono que desiste, ou quem tem triagem no repositório) e nasce a rodada U, em grupo próprio, sem cancelar L. U cai na espera (rc 3) e lê o último `catraca` do head antes de o agregador de L existir (L ainda no passo `pr-texto` ou na fila do runner): `nenhum` ou o vermelho antigo, então U sai `catraca (espera rótulo)`, outro nome. Depois o agregador de L publica `catraca` verde, o último com esse nome no head; a proteção da branch aceita a junção sem o rótulo. A janela é a soma do resto da conferência de L, do passo `pr-texto` e da fila do agregador, da mesma ordem que fila, checkout e regra de U: não é teórica. Antes desta mudança, U cancelava L e o agregador de L (`if: always()`) saía vermelho.
Caminho 2 (corpo/título velho): L nasce com o corpo e o título do instante do rótulo (qualquer rótulo dispara, não só `afrouxa-regra`); o corpo é editado em seguida (rodada E, grupo `codigo`, não cancela L). E reprova o texto, L termina por último com o texto velho e repõe `catraca` verde. O mesmo vale para o título que declara `[afrouxa-regra`.
Severidade: média (o check exigido da conformidade fica verde com o estado vigente reprovado; exige ação no intervalo de dezenas de segundos, por quem pode rotular ou editar o PR).

Correção mínima (dono: `devops-engineer`, workflow; o teste e o mutante, `qa-engineer`): a rodada que não é cancelada precisa provar, **no job agregador** (cujo check-run já existe quando ele roda, de modo que qualquer evento posterior cria um check-run mais novo), que o que a conferência usou ainda é o vigente; se não for, vermelho (falha fechada). Conferir, pela API, com `pull-requests: read` e `issues: read` só nesse job:
1. o head atual do PR é igual a `github.event.pull_request.head.sha`;
2. o título e o corpo atuais são iguais aos do payload;
3. o último evento `labeled`/`unlabeled` do rótulo `afrouxa-regra` é o mesmo que a conferência leu (passe o id dele como saída do job de conferência);
4. erro da API vale como divergência (vermelho).
Alternativa equivalente: manter a rodada de rótulo cancelável por evento posterior do mesmo PR (o `unlabeled` e o `edited` cancelam a `labeled` em andamento) e tratar o "cancelado preso" do defeito original de outro jeito, por exemplo sem a dependência do agregador vermelho do cancelado. Caso de abuso para o teste: linha do tempo labeled(L) → unlabeled(U) com o agregador de L concluindo depois do de U: esperado `catraca` final vermelho ou ausente, nunca verde. Esforço: M.

Fora do delta e sem achado: o grupo segue separado por `github.ref` (sem colisão entre PRs); a rodada do código continua cancelando a obsoleta no mesmo grupo `codigo`; o rótulo continua disparando a catraca (`:8`); o agregador segue com `if: always()` e `permissions: {}` (`:77`, `:79`). Rodadas de rótulo ilimitadas em paralelo (grupo por `run_id`) não custam dinheiro (repositório público) e pedem permissão de triagem: sem caminho de ataque.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática e o teste novo. Faltaram no ambiente o linter de workflow, o analisador de segurança de workflow e o varredor de segredos (lacuna, sem instalação; R-CUSTO).

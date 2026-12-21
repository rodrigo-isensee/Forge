---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: release-0.50.4 (E3.10, PR 1634, revalidação da volta 1: vencimento em UTC)

Gatilhos: afrouxamento de guarda (R-CONFORMIDADE, O1), teto de leitura do controle de erros da promoção (`bin/forge_erros.py`, lido por `scripts/promover-homolog.py:219`).

Afrouxa: sim, coberto pela DECISÃO DO DONO (2026-12-21 08:36) do pedido release-0.50.4, "Sim, 2 MB por 20 dias" (vencimento 10/01/2027, data fixa no código, relógio do sistema, sem variável que adie).

Delta lido: `forge-check parecer delta` de `6ce873bc..cd7d096a`; no domínio, só `bin/forge_erros.py` (a função `hoje()` em UTC em `:67-69`, usada por `teto_do_pedido()` em `:74`); os testes e a spec de mutantes, fora do domínio, conferidos só no que provam o A1.

Rodada anterior (no git, commit `55e861ffe`): A1 (bloqueante, fuso local adiava o vencimento) **fechado**. Evidência: `bin/forge_erros.py:67-69` lê `datetime.now(timezone.utc).date()`, independente do fuso do processo; a sonda S1 refeita com fuso deslocado `+24:59`, `-24:59` e UTC dá a mesma data de UTC nos três e o mesmo teto. Teste: `tests/test_forge_erros.py`, `TetoAmpliado.test_o_fuso_do_processo_nao_adia_o_vencimento` (subprocesso com o fuso deslocado nos dois sentidos, vencimento ontem dá 1 MB e hoje 2 MB); o mutante que troca o relógio de UTC pelo local está em `tests/mutantes/v050-retro-le-pedido-grande.json` e o job de mutação das specs do diff passou no head.

Outros caminhos para adiar, conferidos: ambiente (o módulo só lê `os.environ` em `:208`, para o subprocesso do git, pré-existente e sem relação com o teto); arquivo (a data é constante em `:25`, nenhum arquivo lido decide o teto; `scripts/promover-homolog.py:219` carrega o módulo pelo caminho fixo, sem caminho de busca do ambiente); relógio (o do sistema, fonte que a decisão do dono escolheu; nenhuma biblioteca de falsificação de relógio instalada na estação). Nenhum caminho novo. O `agora` local da janela da retro segue como estava (pré-existente, fora do escopo, já registrado na rodada anterior).

- ci: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste afetado rodado no PC: o módulo de testes do controle de erros, 76 testes, OK, e o teste novo do fuso isolado, OK. Suíte: CI do head cd7d096a verde (suíte 10/10, mutação das 5 specs do diff, instalação, catraca), falta só a bateria que espera o parecer. Ferramentas: leitura do delta e a sonda S1 local; varredura de segredo ou dependência não se aplica (o delta não toca dependência nem credencial).

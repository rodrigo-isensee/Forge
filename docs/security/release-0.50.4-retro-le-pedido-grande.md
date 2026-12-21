---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: 6ce873bc39f62d35e8cab43bc9b4804f193b3ef2
parecer: reprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: release-0.50.4 (E3.7, PR 1634, teto de 2 MB do registro do pedido até 10/01/2027)

Gatilhos: afrouxamento de guarda (R-CONFORMIDADE, O1), teto de leitura do controle de erros da promoção (`bin/forge_erros.py`, lido por `scripts/promover-homolog.py:219`).

Afrouxa: sim, coberto pela DECISÃO DO DONO (2026-12-21 08:36) do pedido release-0.50.4, "Sim, 2 MB por 20 dias" (vencimento 10/01/2027); a etapa E3.4 pede a data fixa no código, o relógio do sistema e nenhuma variável de ambiente que adie.

Lido: o diff inteiro `e21105d0..6ce873bc` (8 arquivos). Escopo do afrouxamento conferido: só o teto do pedido e do histórico arquivado (o mesmo teto que já dividiam antes) sobe; `ler_bytes` segue com o `TETO` de 1 MB por padrão; a retro e o `historico.md` não mudam (`tests/test_forge_erros.py`, `TetoAmpliado.test_teto_da_retro_nao_muda`); a data é constante no código, sem arquivo nem variável lida. Falha um ponto: a data vem do relógio local, e o fuso é variável de ambiente (A1).

## Achados
- A1 (bloqueante) bin/forge_erros.py:68 · explorável: S1. teto_do_pedido compara a data local (agora() é datetime.now sem fuso) com o vencimento; a variável TZ atrasa essa data em até ~25 h e mantém os 2 MB depois de 10/01, contra a E3.4 (sem variável de ambiente que adie).

## Sondas
- S1 · TZ='AAA+24:59' python3 -I -c 'import sys,datetime;sys.path.insert(0,"bin");import forge_erros as fe;print(fe.agora().date(), datetime.datetime.now(datetime.timezone.utc).date())' · espera: a mesma data nos dois · obtido: 2026-12-20 2026-12-21 (com TZ=UTC: 2026-12-21 2026-12-21)

## Detalhe dos achados
**A1.** Evidência: `bin/forge_erros.py:20` (`agora = datetime.datetime.now`, ingênuo, no fuso do processo) e `:68` (`agora().date() <= FIM_DO_AMPLIADO`); o comentário de `:22-23` diz "sem variável que adie", e a variável de fuso adia. Caminho: o agente que roda a promoção em 11/01, travado pela recusa do registro acima de 1 MB, prefixa o comando com uma variável de fuso de deslocamento -24:59 (aceita pela biblioteca de C, conferida na S1); `teto_do_pedido()` ainda vê 10/01 e lê 2 MB por até cerca de um dia a mais. Ganho limitado (um dia), mas é exatamente o caminho que a etapa E3.4 e este brief excluem, e o fuso da máquina (aqui, -03) já desloca o fim em relação ao do CI (UTC). Severidade: baixa no impacto, bloqueante por ser requisito da decisão com gatilho (R-SEGURANCA). Correção mínima: o vencimento lido por um relógio com fuso fixo, independente do ambiente, por exemplo `hoje = lambda: datetime.datetime.now(datetime.timezone.utc).date()` usado só em `teto_do_pedido` (o `agora` da janela fica como está), com os testes fixando `fe.hoje`; um teste que roda o módulo em subprocesso com a variável de fuso a -24:59 e confere que a data é a de UTC; e um mutante que troca o relógio de UTC pelo local. Em UTC o prazo acaba às 21:00 de 10/01 no fuso -03, dentro dos 20 dias decididos. Esforço: P. Dono: tech-lead (autor do PR 1634).

Fora do escopo do achado (pré-existente, sem mudança neste PR): o mesmo `agora` local decide o fim da janela da retro (`bin/forge_erros.py:119` e `:145`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste afetado rodado no PC: o módulo de testes do controle de erros, 75 testes, OK. Suíte: CI do head 6ce873bc verde (suíte 10/10, mutação das 5 specs do diff, instalação, catraca), falta só a bateria que espera o parecer. Ferramentas: só leitura do diff e a sonda S1 local; nenhuma varredura de segredo ou dependência se aplica (o diff não toca dependência nem credencial).

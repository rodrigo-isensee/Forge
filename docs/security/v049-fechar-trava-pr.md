---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-pr
commit: ac706fb5f0dec32deec3c6e52ec0cd65068a8772
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, trava por PR no forge-fechar (E1.158, I-152), PR 1176, volta 1

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`, guarda de merge e de limpeza), arquivo de estado em `~/.forge-contrib/run`.

Etapa E1.198, revalidação por delta. Lido: `forge-check parecer delta` de `d0200514..ac706fb5`, no domínio `bin/forge-fechar` e `tests/test_fechar_trava_pr.py` (fora: `tests/mutantes/v049-fechar-trava-pr-3.json`). A rodada anterior fica no git (`f22514fc`). CI do head ac706fb5 todo verde (run 47296958010, instalação e as 10 partes da suíte inclusas); `tests.test_fechar_trava_pr` rodado aqui com carga 2,7: 14 testes, OK. Mutantes M16 e M17 não rodados por mim (são do QA).

## Estado dos achados anteriores
- A1 fechado: `inicio_do_pid` (`bin/forge-fechar:2008-2015`) lê o campo 22 de `/proc/<pid>/stat` (tiques desde o boot, sem TZ, locale nem relógio) e só quando o pid de `/proc/self/stat` é o `$BASHPID`, isto é, quando o /proc é do próprio espaço de pids; senão, `vivo` pelo `kill -0`. O corte `${st##*)}` remove até o último `)`, então um comm com `)` ou espaço não desloca os campos; o índice 19 confere com o `awk '{print $22}'` em `/proc/1/stat` (sonda aqui). Prova: `test_pid_vivo_pelo_campo_22_para_com_qualquer_tz_e_locale` (três pares TZ/locale). No sandbox o teste cai no ramo `vivo`; o ramo do campo 22 roda no CI.
- A2 fechado: as duas variáveis nascem vazias em `bin/forge-fechar:193`, antes do `trap fim EXIT` (`:577`), e a inicialização antiga de `:2005` saiu. Prova: `test_trava_e_trava_minha_do_ambiente_nao_apagam_arquivo`.
- A3 segue aberto como recomendado `não explorável` (fora do delta, inalterado): vira cartão, sem bloquear.

## Achados
- A3 (recomendado) bin/forge-fechar:2062 · não explorável: com três sessões na mesma janela de microssegundos, a devolução da trava pode falhar depois do `mv`, e a trava viva de B some com C já dentro; só a releitura do PR antes do merge separa. Vira cartão (inalterado desde f22514fc).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, o arquivo de testes do item (14, OK) e a sonda do índice do campo 22.

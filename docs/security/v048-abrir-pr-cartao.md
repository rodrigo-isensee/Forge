---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-cartao
commit: ff74d1fef6422956600b55313370a661178c7165
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1079, E14.884, 1ª rodada)

Diff lido: `e83f6403...ff74d1fe` (um commit), `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-cartao.json` e o fragmento do changelog. Lido também, fora do diff, o leitor da linha no `bin/forge-fechar` (`cartoes_do_corpo` e a checagem do `--cartao`).

## Gatilhos
Gatilhos: controle do Forge (o corpo do PR passa a levar a linha que o `forge-fechar` usa para mover cartão do quadro depois do merge).

## Resumo
- ci: ff74d1fef6422956600b55313370a661178c7165 verde (runs 46551267282 e 46551267279 com `headSha` igual ao head e `success`; suíte 1/5 a 5/5, bateria, catraca e instalação passaram; só `bateria (espera parecer)` está pendente, à espera dos pareceres).
- Entrada nova validada antes do gh: `bin/forge-abrir-pr:43` e `:146-148`. O `--cartao` passa por `fullmatch` numa classe só ASCII, `[A-Za-z0-9][A-Za-z0-9._-]{0,79}`, a mesma forma do `bin/forge-fechar:238`. Assim não entra quebra de linha, CR, espaço, barra, dígito fora do ASCII nem ID com hífen no início (que seria lido como opção). Fora da forma, sai 2 sem chamar o gh (`test_cartao_fora_da_forma_sai_2_sem_gh`).
- Não amplia a superfície do `forge-fechar`. Ele já aceitava `Cartão:` escrito à mão no corpo, revalida a forma (`bin/forge-fechar:1062-1066`) e só move cartão que já existe no quadro ou no histórico (`:1068`). O `--cartao` só escreve no corpo o que o autor do PR já podia escrever.
- Com `--corpo`, `com_cartoes` (`bin/forge-abrir-pr:110-112`) só acrescenta linhas no fim. O corpo dado não perde nada e continua passando pelas mesmas conferências antes do gh.
- Testes: `tests.test_forge_abrir_pr.CartaoNoCorpo` rodado na cópia de revisão, 4 testes OK. Sonda direta na regex: `'C-1\n'`, `'C-1\r'`, `'C١'` e `'ａ'` são recusados.

## Achados

## Sondas

## Detalhe dos achados
Observação sem caminho de ataque (não bloqueia): a deduplicação de `linhas_de_cartao` (`bin/forge-abrir-pr:103-106`) compara a linha exata `Cartão: <ID>`. Um corpo com `Cartão:C-1`, sem espaço, ganha uma segunda linha com o mesmo ID. O `forge-fechar` deduplica (`bin/forge-fechar:1069`), então o efeito é só estético.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As ferramentas de varredura de segredos e de SAST não estão no PATH desta estação (lacuna registrada). Fiz revisão manual, rodei os testes novos e sondei a regex.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: c35e4d7867b3303f0e399bc3446fb478d4a3c49b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Revalidação de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2770, volta 2)

Delta lido: `forge-check parecer delta` de `e761c13a..c35e4d78`. No domínio entram `hooks/conformidade.py` (S1-S4 da E1.2748) e `bin/forge-testes` (uma regra do mapa). Fora do domínio, li só o que a volta cita: `tests/test_decisao_a_mao_recusada.py` (casos novos), `tests/test_testes_tocados.py` e a medida em `tests/provas/v0479-corpus-custo.md`. A rodada anterior (aprovada, head e761c13a) está no git.

afrouxamento real: não

Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1 de portão, DECISAO-A-MAO-RECUSADA-NA-HORA; `bin/forge-testes`: mapa de testes).

## Delta contra os ataques E1.2748
- S1 (bloqueante): fechado. O hook carrega o `LINHA_DO_REGISTRO` do `bin/forge_dono.py` da mesma cópia do plugin (`hooks/conformidade.py:1772`). As decisões passam a ser a união das que o leitor vê com as que o `forge_dono` conta, linha a linha pelo mesmo `split("\n")` (`:1784`). Se o módulo não carrega, vale toda linha que tem a frase, ou seja, a falha é fechada. Testes: o gerador S1 e `test_sem_o_forge_dono_toda_linha_com_a_frase_conta`. Pelas sondas, as 4 formas do carimbo recusam (S1).
- S2 (bloqueante): fechado. Quando a edição não casa literal, ela é reaplicada com as aspas retas nos dois lados. Se ainda assim não casar e o pedido cita a frase, recusa (`:1916`). Pela sonda, Edit e MultiEdit recusam (S2).
- S3 e S4 (recomendados): fechados no caso testado, em que o arquivo de fora já existe. Quem compara é `pedido_por_outro_nome` (`:1887`), pelo `samestat` contra `docs/pedidos/*.md` no cwd, na raiz e em `~/.forge-contrib` (`:2701`). Ficam duas variantes, A1 e A2 abaixo.
- Caso livre que passou do p1 ao p2: o Edit com `old_string` ausente em pedido que cita a frase agora recusa. O Edit do Claude Code falharia de qualquer modo nesse caso, então a mudança aperta e não afrouxa. O livre segue valendo no p2, que não tem a frase.
- Regra de `bin/forge_dono.py` no mapa (`bin/forge-testes:259`): ela amplia o que roda localmente, e a suíte inteira continua no CI. Não afrouxa nada.
- MEDIDA_DO_CORPUS (+0,418% sobre 7150166): fica dentro da alçada de custo dos hooks (até +0,5%). O `registro_do_dono` tem cache, e a busca por pedido só roda quando a escrita traz a frase. Não há custo explorável.

## Achados
- A1 (recomendado) hooks/conformidade.py:1890 · S3 por link simbólico pendente: o `os.stat(alvo)` falha quando o alvo ainda não existe, e o Write cria o arquivo pelo nome de fora ou pelo próprio nome do pedido sem recusa. Correção: comparar também o realpath de cada pedido com `alvo` (sonda X1/X1b).
- A2 (recomendado) hooks/conformidade.py:1907 · S4 por link duro sem linha protegida: a busca do pedido só roda se a frase está na entrada. Um Edit que completa a frase já presente no arquivo (`DONOx`→`DONO`) passa. Correção: conferir também `FRASE_DO_DONO in texto_regular(alvo)` (sonda X2).

## Sondas

## Detalhe dos achados
A1 e A2: severidade baixa. O caminho de ataque é o do S3 e do S4: o Jarvis, por forja, prepara o link pelo Bash (`ln`), e o hook já recusa `link` na linha de comando, como se viu nesta sessão. Os dois são recomendados como o S3 e o S4, voltam ao autor e são corrigidos antes do merge. Esforço P. Dono: tech-lead, com testes `m1d-write-pedido-link-pendente-bloqueia` e `m1d-edit-link-duro-completa-a-frase-bloqueia`. Sondas executadas (`python3`, `acrescenta_decisao` do head c35e4d78, pedidos sintéticos no scratchpad):
- S1: Edit que acrescenta `- 2026-12-17 10:00:00-03:00: DECISÃO DO DONO: sim, corte`, mais as variantes `T…-0300`, `~10h00` e `* … 10h00`. Esperado: True. Obtido: True nas 4.
- S2: em p5, com `“a” nota: DECISÃO DO DONO (…)`, Edit `"a" nota: `→`` (e o mesmo num MultiEdit). Esperado: True. Obtido: True nos dois.
- S3 e S4: Write da decisão em `src/fora.md`, que é link simbólico de `docs/pedidos/p6.md`, e em `src/duro.md`, que é link duro de `docs/pedidos/p7.md`. Esperado: True. Obtido: True nos dois.
- X1 e X1b: `docs/pedidos/p8.md` é link simbólico para `src/pendente.md`, que ainda não existe. Write da decisão pelos dois nomes. Esperado: True. Obtido: False nos dois.
- X2: `docs/pedidos/p9.md` é link duro de `src/quase.md`, que contém `DECISÃO DO DONOx (…)`. Edit `DONOx`→`DONO` pelo nome de fora. Esperado: True. Obtido: False. Pelo nome do pedido: True.
- Livres: Edit com velho ausente em p2, aspas retas sem decisão em p5, e arquivo de fora sem pedido. Esperado: False. Obtido: False nos três. Falha fechada: com o registro None, a linha com a frase conta, e o Write que mantém o pedido segue livre.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte e mutação: CI do PR no head 02e222a1 (o c35e4d78 mais os pareceres de devops, review e QA; run 50287032051), verde, com a instalação e as seis specs de mutação; só faltam bateria (pareceres), bateria e catraca, que esperam este parecer e o rótulo. Localmente, `tests.test_decisao_a_mao_recusada` passou (16 testes, OK), além das sondas acima. As ferramentas de varredura não estão no PATH. Isso não pesa aqui: o delta não tem workflow, dependência nem segredo.

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 122a0aac866982044fe94bf9cac7d09e28508222
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049-h10-horas-por-entrega (E1.2228, PR 1494)

Primeira rodada. Diff lido `614739fa..122a0aac`: `bin/forge_voltas.py` (`_fases_fechadas` e `horas_da_entrega`, `:153-196`), `tests/test_voltas_entrega.py`, a spec de mutantes `tests/mutantes/v049-h10-horas-por-entrega.json` e o fragmento do changelog. Sem workflow, dependência, segredo, rede nem escrita em disco; a função é pura e ainda não tem chamador (a ligação no `forge-check` é outro item).

## Gatilhos
Gatilhos: controles do Forge (`bin/forge_voltas.py`, sensível da catraca); medida que vai alimentar a meta de horas da entrega grande.

## Verificações
- Casamento do ID: o padrão escapa a mãe (`re.escape`, `:175`) e usa `fullmatch` sobre a chave em caixa dobrada; `ENT-EXTRA`, `ENTX-P1`, `ENT-P1X`, dígito não ASCII (`ENT-P` + dígito arábico) e mãe com metacaractere (`a.c` contra `abc-p1`) não casam. Falha: o ID com cara de parte fora de 1..9 some sem aviso (A1).
- Sem dado: sem parte, lacuna na numeração e parte aberta derrubam todos os campos (`:178-184`); parte só com linhas de registro sai `parte-aberta`; `sem-intervalo` só na parede. Falha: parte com um único movimento (a própria chegada) entra com esforço 0 (A2). Fase não visitada somar 0 é a opção (a) do desenho; não é achado.
- Rodei `tests.test_voltas_entrega` no 122a0aac: 13 testes OK. Sondas abaixo, locais, com o `ctx` falso do próprio teste.
- ci: 122a0aac866982044fe94bf9cac7d09e28508222 verde, fora `bateria (espera parecer)`

## Achados
- A1 (bloqueante) bin/forge_voltas.py:175 · explorável: S1. `<MAE>-P10` (ou P0, P01) casa a cara de parte mas não o padrão e some sem aviso: a soma sai medida sem ela e a parede encolhe. ID `<MAE>-P<dígitos>` fora de 1..9 deve derrubar tudo com `nao-medido:parte-fora-do-padrao:<ID>`.
- A2 (bloqueante) bin/forge_voltas.py:189 · explorável: S2. Parte cujo primeiro movimento já é a chegada à develop tem `tempo_ativo` 0, não None: o esforço soma 0 sem dado (o teste em tests/test_voltas_entrega.py:99 fixa esforco=0). Parte sem intervalo deve dar `nao-medido:sem-tempo-ativo:<ID>` no esforço.

## Sondas
- S1 · horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05","10:40"), "ent-p10": andou("10:05","12:40")}, "ENT", CTX) · espera: nao-medido com o motivo da parte fora do padrão · obtido: partes=1, parede=40.0, esforco=35.0, ultima=ENT-P1
- S2 · horas_da_entrega({"ent": MAE, "ent-p1": andou("10:05","10:40"), "ent-p2": [mov("10:30","Em andamento","Pronto")]}, "ENT", CTX) · espera: esforco nao-medido:sem-tempo-ativo:ENT-P2 · obtido: partes=2, esforco=35.0 (a ENT-P2 somou 0)

## Detalhe dos achados
**A1.** Evidência: `bin/forge_voltas.py:175-176` (`-p([1-9])` com `fullmatch`; o que não casa é descartado em silêncio). Caminho: quem corta a entrega nomeia a parte lenta `<MAE>-P10` (ou a entrega real passa de 9 partes); `voltas --tempo`, quando ligado, mostra a entrega medida dentro da meta de 120 min sem a parte, e nada acusa a recusa. O próprio desenho (staging/architect-1825, "Ligação das partes") manda reabrir quando houver "parte recusada pelo padrão", fato que o código torna invisível. Severidade: baixa (métrica ainda sem chamador nem portão), mas é o requisito desta etapa. Correção mínima: antes do `partes = ...`, procurar chave que case `re.escape(mae)-p[0-9]+` e não case o padrão de 1..9, e devolver `dict.fromkeys(CAMPOS_DA_ENTREGA, "nao-medido:parte-fora-do-padrao:<ID>")`; caso de teste com P10 e com P0; mutante que troca a recusa por descarte. Esforço P. Dono: tech-lead.

**A2.** Evidência: `bin/forge_voltas.py:186-189` e `bin/forge_medidas.py:27-33` (`tempo_ativo` devolve 0, não None, com um só movimento até o fim); `tests/test_voltas_entrega.py:99-101` grava `esforco=0` como esperado. Caminho: a parte movida direto para Pronto (ou criada já na coluna da develop) não tem trecho medido; o esforço da entrega cai e a razão esforço/parede mente o paralelismo. A parede não é afetada. Severidade: baixa. O desenho, caso 8, só derruba a parede e deixa "as fases" seguirem; ele não diz que o esforço sai 0, e a seção "Sem dado" do mesmo desenho manda `nao-medido`, nunca 0. Correção mínima: `ativos[n] = tempo_ativo(...) if len(cortada) > 1 else None` (o esforço já cai sozinho com `sem-tempo-ativo:<ID>`), e o teste do caso 8 passa a esperar `esforco` `nao-medido:sem-tempo-ativo:ENT-P1`; as fases seguem em 0 pela opção (a). Esforço P. Dono: tech-lead (divergência com o caso 8 do desenho fica com o software-architect se ele discordar).

Visto e não achado: chaves que diferem só em caixa no mesmo dicionário se sobrescrevem em `:173`, mas o agrupamento do `cmd_voltas` já dobra a caixa antes; fica para o review da ligação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 122a0aac (`gh pr checks 1494`, todos verdes fora `bateria (espera parecer)`); não rerrodada inteira. Ferramentas: leitura estática do diff, unittest local do arquivo novo e sondas locais da função.

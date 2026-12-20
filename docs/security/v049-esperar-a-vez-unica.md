---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-a-vez-unica
commit: 766d74fdd1904149b3ca375e85bfa5f2b63d90ff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-esperar-a-vez-unica

PR 1622 (E1.3080), etapa E1.3105, volta por delta. A rodada anterior (reprovado, commit `b4344bc9b`, parecer em `a8e4fc83d`) fica no git.

## Gatilhos
Gatilhos: código de controle da fábrica em `bin/` (o `forge-testes`), hook protegido `.githooks/pre-push` (guarda E13.1 do plano dirigido), specs de mutante das guardas.

## Delta lido
`forge-check parecer delta`, intervalo `b4344bc9b..766d74fdd`: no domínio `.githooks/pre-push`, `bin/forge-testes` (só o MAPA) e `tests/test_pre_push_link_apoio.py`; fora dele, lidos também, `tests/mutantes/v0456-e13.json`, `tests/mutantes/v049-esperar-a-vez-unica.json` e `tests/test_testes_tocados.py`.

## Afrouxamento
Não há afrouxamento real. A única mudança no hook protegido é somar `[ ! -L bin/forge_semaforo.py ]` à condição da função `afetados` (`.githooks/pre-push:585`): a guarda fica mais estrita, nenhuma condição sai. A spec da guarda E13.1 (`tests/mutantes/v0456-e13.json`) só passa a casar a linha nova e segue tirando a condição do apoio; a spec nova em `tests/mutantes/v049-esperar-a-vez-unica.json` tira a do semáforo e aponta o teste da S1. Com isso, o afrouxamento por cobertura da rodada anterior (o módulo novo executado ao carregar, fora da guarda) está fechado.

## Achados anteriores
- A1 (bloqueante): corrigido. `.githooks/pre-push:585` recusa o semáforo como link. Sonda S1 repetida como `tests/test_pre_push_link_apoio.py` (caso do semáforo como link para arquivo de fora do clone que grava uma marca): com a guarda, suíte inteira e sem marca (OK); com a condição tirada à mão numa cópia minha, o teste falha com o plano dirigido e a marca gravada, como a S1 obteve.
- A2 (recomendado): corrigido. `GuardaCobreOsModulosCarregados` em `tests/test_pre_push_link_apoio.py` lê os `spec_from_file_location` do `bin/forge-testes` por `Path(__file__).resolve().parent` e exige cada módulo na condição; com a condição tirada, falha também. O piso de 2 carregados avisa se o padrão de carga mudar.

Fora do delta e sem achado: a outra carga pelo caminho do `forge-testes` (`bin/forge-testes:1418`, o gerador único) só roda no `--regerar`, não no `--listar` do plano dirigido.

## CI
- ci: 766d74fdd1904149b3ca375e85bfa5f2b63d90ff verde (todos os checks concluídos e verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, `tests.test_pre_push_link_apoio` e `tests.test_esperar_a_vez_unica` locais (8 OK) e a mutação manual da guarda (2 falhas esperadas, arquivo restaurado). Faltam no ambiente (lacuna, sem instalação): varredor de segredos, SAST e linters de workflow; o delta não traz segredo nem workflow.

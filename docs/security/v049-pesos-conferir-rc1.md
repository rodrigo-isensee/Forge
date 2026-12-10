---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rc1
commit: af149c6c27745e31f2e5092dfe12a80e92ce63a6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1276, E1.692)

Escopo: diff `6783ca1b..af149c6c` (`scripts/pesos-do-ci.py`, `tests/test_pesos_do_ci.py`, `tests/mutantes/v049-pesos-conferir-rc1.json`, fragmento do changelog). O `--conferir` passa a ler a API do GitHub (via `coletar`, o mesmo leitor da geração) e compara peso com tempo medido.

## Gatilhos
Gatilhos: integração externa com credencial (GH_TOKEN, API do GitHub), controle (portão `--conferir` da marca de versão).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, por ameaça do brief:

- **Vazamento do token no log:** a saída nova só leva o nome da unidade (alfabeto `[A-Za-z0-9_.]` e do plano, `scripts/pesos-do-ci.py:141`), números e o resumo de contagens (`:207`); o erro de rede/HTTP/JSON continua impresso só pelo tipo (`:262-264`, que agora cobre também o `--conferir`, pois `coletar` roda dentro do mesmo `try`). Sonda: `HTTPError` com o token na URL e na mensagem, e `GITHUB_API_URL=http://127.0.0.1:9` com `GH_TOKEN` posto: rc 1, stderr `erro ao ler a API (HTTPError|URLError)`, token ausente da saída. Não explorável.
- **rc 0 falso pela API:** erro de rede, HTTP 4xx/5xx (inclusive 401 de token inválido e 403 de limite) e JSON ilegível saem 1 (falha fechada). Resposta 200 sem execução válida dá rc 0 com aviso `sem amostra para conferir o tempo ... só as chaves` (`:255-256`), modo degradado documentado no docstring (`:23`) e coberto por `test_conferir_com_peso_que_nao_e_numero_nao_quebra_e_sem_amostra_avisa`. Forjar essa resposta exige controlar o `GITHUB_API_URL` do próprio operador (mesma fronteira de confiança) ou quebrar o TLS da API; a anotação forjada por PR segue barrada pelos filtros já revisados (execução do próprio repositório, PR mesclado, fork nunca, `:61-87`, `:123-145`). O ativo é a divisão da suíte em partes (equilíbrio de tempo), sem efeito de autorização. Não explorável.
- **Peso adulterado no arquivo:** `type(peso) not in (int, float)` descarta bool e texto (`:107`); NaN no arquivo escapa desta comparação, mas `scripts/suite-partes.py:191` já exige peso finito e não negativo, e o arquivo só entra por PR revisado. Sem caminho de ataque.
- **Custo (R-CUSTO):** só a API REST do GitHub, gratuita; o número de chamadas segue limitado por `--execucoes` (1..30) e `2 * limite`; nenhum workflow roda o `--conferir` (é passo manual do tech-lead, `skills/trabalho-em-paralelo/ritmo-e-corte.md:53`). Nada pago.
- **Teste sem rede:** os testes do `--conferir` injetam `ler=FalsaApi(...)` (`tests/test_pesos_do_ci.py:377`, `:390`, `:419`); o de `:429` não chega a `coletar` (arquivo não objeto), e `leitor_da_api` não abre conexão ao ser criado.

Suíte: CI do head `af149c6c` (run 47598996198) verde em todas as pernas, `instalação (python 3.14)` (ponta a ponta) inclusa; o único check pendente é `bateria (espera parecer)`, que aguarda os pareceres. Rodei localmente `tests/test_pesos_do_ci.py` (32 testes, OK) e as sondas acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais com a biblioteca padrão. Ausentes no PATH (lacuna, não instaladas): o varredor de segredos, o SAST e o auditor de dependências da skill; o diff não adiciona dependência.

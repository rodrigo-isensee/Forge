---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-leitura-sem-fila
commit: ae26cf876f1008d587f41d09050f6d54d7aaabb2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, ritmo do config já lido (PR 1713, E1.3800, 2.ª rodada)

- ci: ae26cf876f1008d587f41d09050f6d54d7aaabb2 verde

Fora desse verde, só o que espera parecer e rótulo do dono.

## Delta lido
`6dab4209..ae26cf87`: fora dos pareceres, só a última frase de `changelog.d/v049-ritmo-leitura-sem-fila.md`. Nenhum código nem teste mudou.

**A1 da 1.ª rodada: fechado.** A frase nova fala só da leitura do `ritmo` e confere com o código:
- "sai do config que o hook já leu": `ritmo_do_projeto` (`hooks/agentes.py:279-283`) recebe o config pronto. O hook `agentes` o lê em `principal` e reusa o guardado no teto (linha 1693); o `vigia` passa o mesmo config que acabou de ler para o teto (`hooks/vigia.py:732`).
- "não abre mais o arquivo, e por isso não para": a função só consulta o dicionário e valida o valor; não há abertura de arquivo nela.
- Exposição: a frase descreve o defeito que este PR conserta e não aponta falha aberta.

`tests.test_ritmo` rodado aqui no head: 50 testes, verdes.

## Afrouxamento
afrouxamento real: não

O delta é só texto do changelog. Para o resto do PR vale o motivo da 1.ª rodada, sobre código que não mudou:
- **Arquivo protegido:** `hooks/_comum.py:2742` acrescenta a chave `ritmo` ao config; nenhuma outra chave nem a recusa do config que não é objeto muda.
- **Testes que saíram de `tests/test_ritmo.py`:** os casos ilegíveis estão em `test_config_que_nao_se_le_recusa_e_diz_a_causa`, que roda o hook inteiro e exige a recusa.
- **`test_projeto_existente_sem_o_campo_vale_equilibrado_e_o_teto_de_antes`** (a catraca pede conferência): espera os mesmos valores, `equilibrado` e 3; só a origem mudou.

## 1.ª rodada
O parecer completo sobre o código, no head 6dab4209, está no commit b575f26d desta branch: leitura prévia, arquivos fora do primeiro brief, `vigia` e teste do token. Não foi refeito aqui.

## Sondas

## Parecer
Aprovado no head ae26cf87, sem achado aberto. O rótulo da catraca é do dono.

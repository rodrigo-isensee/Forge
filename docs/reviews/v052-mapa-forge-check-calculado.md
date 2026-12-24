---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-forge-check-calculado
commit: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, o módulo novo que usa o forge-check entra sozinho no plano (E900.62, PR 1741)

## Achados

- A1 (recomendado) tests/test_mapa_calculado.py:53 · nenhum teste põe a importação fora da 1.ª linha: sem o `re.M` de `bin/forge-testes:209`, os testes novos e o `MapaDoForgeCheck` seguem verdes e o cálculo perde 100 dos 195 módulos (reproduzido). Somar um caso com a importação na 2.ª linha e o mutante dele.
- A2 (recomendado) tests/test_testes_tocados.py:1370 · o `MapaDoForgeCheck` compara a lista final, e a lista escrita encobre o que o cálculo deixar de achar entre os 195 de hoje. Comparar também `usam_o_forge_check(RAIZ)` com `modulos_que_usam()`, o mais tardar no PR que apagar a lista escrita.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. O cálculo só soma módulos à lista escrita, que continua inteira; nenhum teste, regra do mapa ou guarda sai.

**A lista final é a mesma?** Sim. Comparei a develop de hoje (7fefdd11cd33f4d4df2269402ebb65380c6459d5) com a junção simulada desta branch nela, sem conflito: 195 módulos antes e depois, na mesma ordem, e o mesmo plano de `bin/forge-check`, com 200.

**A regra é a mesma do `MapaDoForgeCheck`?** Sim. Na árvore da junção, as duas dão os mesmos 195 módulos. Por leitura, coincidem nas formas do caminho, na linha de importação, no apoio de um nível, nas duas exclusões e no oráculo. A expressão reescrita por velocidade deu o mesmo resultado em 14 formas. Única diferença: o `test_catraca` só entra se o arquivo existe, o que não muda nada neste repositório.

**Uma diferença futura aparece como falha?** Aparece no CI quando muda a lista final: módulo a mais cai em "sobram", e módulo novo que o cálculo não ache cai em "faltam". Não aparece enquanto a lista escrita encobre a perda (A1 e A2). Não bloqueia: hoje o plano não encolhe, e o módulo novo esquecido fica vermelho no CI.

**Um erro no cálculo encolhe o plano calado?** Não. O arquivo ilegível derruba o script com o nome dele, sem plano na saída. Quem o chama trata a falha pelo lado seguro: o `pre-push` com o plano ligado roda a suíte inteira, o `bin/forge-mutante` roda os testes declarados inteiros e o `scripts/conferir-reversao.py` não dá veredito.

**As duas specs a mais cabem na entrega?** Sim. São 21 mutantes, 7 por arquivo, e a prática pede outra spec acima de 8. Li os 21: cada um cai no teste declarado pelo motivo que a guarda descreve. Das guardas do diff conferidas à mão, só o `re.M` ficou sem teste que o segure (A1).

**Código:** 29 linhas em `bin/forge-testes`, um comportamento só, com critério de reversão e métrica no PR.

**Testes rodados aqui:** `tests.test_mapa_calculado` e `tests.test_testes_tocados.MapaDoForgeCheck`, 11 testes, OK. Suíte e mutação lidas do CI. O tempo a mais do `--listar` é medida do autor; não a refiz.

- ci: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e verde

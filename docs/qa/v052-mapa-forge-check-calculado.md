---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-forge-check-calculado
commit: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v052, o módulo novo que usa o forge-check entra sozinho no plano (E900.64, PR 1741)

- ci: 89802ac358bf71b01e7ef78ff572f4d8ad93b83e verde

## Achados

- A1 (recomendado) bin/forge-testes:218 · módulo de teste novo em `tests/evals/` que cita o script não entra no cálculo, e o `MapaDoForgeCheck` segue verde (reproduzido); é o mesmo alcance da conferência da base. Decidir se a subpasta conta antes de apagar a lista escrita.

## Parecer
Aprovado, sem bloqueante. Os recomendados do review e da segurança não se repetem aqui.

afrouxamento real: não. O cálculo só soma módulos à lista escrita, que continua inteira; nenhum teste, regra do mapa ou guarda sai.

**Teste novo que usa o script entra no plano sem editar a lista?** Sim, para módulo na raiz de `tests/` (limite em A1). **O plano de hoje fica igual, no mesmo tempo?** Sim. **Cada guarda tem mutante que cai pelo motivo certo?** As condições mudadas têm mutante declarado e os 21 caem pelo motivo certo, por leitura; a expressão da linha de importação tem uma parte sem mutante, já apontada no review.

## Obrigação → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo novo que usa o script entra sem editar a lista | `tests.test_mapa_calculado` e prova de uso 1 | direto, pelo apoio | passou |
| Dois ramos com módulo novo se juntam sem conflito | prova de uso 2 | o mesmo ponto da lista na base | passou |
| Plano de hoje igual antes e depois | prova de uso 3 | lista, ordem e mapa | passou |
| `--listar` até 0,5 s mais lento | prova de uso 4 | 0,5 s | passou |
| Arquivo ilegível não some do plano | `test_arquivo_ilegivel_faz_o_script_falhar_com_o_nome_dele` | texto fora do UTF-8, link solto | passou |

## Cenários e resultado real
Provas de uso em cópias de brinquedo do repositório, fora da árvore revisada.

1. **Entra sozinho.** Um módulo que cita o script e outro que chega a ele por um `tests/apoio_*.py`: os dois aparecem em `bin/forge-testes --listar bin/forge-check`, sem editar `bin/forge-testes`, e o `MapaDoForgeCheck` passa na árvore juntada.
2. **Sem conflito.** `git merge-tree` entre os dois ramos no head: saída 0, sem conflito. Na base, cada ramo soma o seu módulo ao fim da lista escrita: `CONFLICT (content)` em `bin/forge-testes`.
3. **Mesmo plano.** Script da base contra o do head, na mesma árvore: 195 módulos na mesma ordem e mapa igual; `planejar` e `planejar_afetados` iguais em 10 caminhos (200 módulos para `bin/forge-check`). O cálculo sozinho acha os 195. Repetido com a develop atual (2ded76de55d920b190454614213977bccdff7786) juntada a esta entrega: mesmo resultado.
4. **Tempo.** `--listar bin/forge-check`, 15 execuções alternadas por lado, duas rodadas: mediana 0,291 para 0,529 s (mais 0,238 s) e 0,330 para 0,682 s (mais 0,352 s), saída idêntica antes e depois nas duas (a segunda já sobre a develop atual). Máquina com carga (cgroup sem `cpu.pressure`; `cpu.stat` na segunda rodada: usage 526206006989 para 526268507412 us, throttled 504644420008 para 504723400573 us).

**Testes do diff:** `tests.test_mapa_calculado`, `MapaDoForgeCheck` e `Oraculos`: 15 testes, OK.

**Vermelho antes do verde** (`bin/forge-testes --vermelho 2cf78788c34a68e3fdf552462adb21bebf027461 --modulos test_mapa_calculado`; o head tem só pareceres sobre o código revisado):
```
vermelho: base=2cf78788c34a head=c70a9ab1ea1c módulos=test_mapa_calculado (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-mapa-forge-check-calculado.md, docs/reviews/v052-mapa-forge-check-calculado.md, docs/security/v052-mapa-forge-check-calculado.md
contagem: prova (API ausente)=6; prova (asserção)=2
```

**Mutação:** `bin/forge-mutante --cobertura --base 2cf78788c34a68e3fdf552462adb21bebf027461` lista só linhas `coberta`. A rodada das três specs `tests/mutantes/v052-mapa-forge-check-calculado*.json` não foi repetida aqui: vale a do CI no head revisado, os três jobs verdes.

**CI:** no head revisado, suíte nas 10 partes, mutação, instalação, catraca e verificações longas concluídas com sucesso.

**Não se aplica:** acessibilidade, E2E e contrato de API (mudança só no planejador de testes).

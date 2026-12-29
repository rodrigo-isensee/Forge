---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-termos
commit: 813ffa6c9cbae5026880632aa04e7c5308a48070
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049, `parecer publicar` e termo proibido (PR 1901, E1.4268)

Veredito: no Forge, o parecer com termo da lista é recusado antes de chegar ao PR; o projeto segue como antes.

afrouxamento real: não. O diff de `bin/forge-check` só acrescenta uma recusa; nada que era recusado passa a ser aceito. O rótulo pedido pela catraca é pela mudança no próprio arquivo de controle (`R-CONFORMIDADE`), conforme o log da conferência.

- ci: 813ffa6c9cbae5026880632aa04e7c5308a48070 verde

Checks do head verdes; pendente só `bateria (espera parecer)`. Mutação no CI: os 8 mutantes declarados morreram, nenhum sobreviveu. Não rodei a suíte nem os mutantes à mão, como pede o brief.

## Achados

- A1 (recomendado) bin/forge-check:5208 · a recusa por lista ou detector ilegível diz o que houve, mas não o próximo passo nem qual lista falhou (a da ferramenta ou a da develop). Visto na sonda com termos inventados. A recusa por termo traz o próximo passo.

## Critério → teste → resultado
Critérios tirados do brief (não há especificação com `CA-n`). Testes em `tests/test_publicar_termos.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 parecer limpo publica | `test_controle_texto_neutro_publica`, `test_t1_palavra_parecida_passa` | palavra parecida com o termo | passou |
| CA-2 parecer com termo é recusado, sem repetir o termo e sem chamar o `gh` | `test_t1_termo_recusa_sem_repetir`, `test_t1_termo_no_frontmatter`, `test_t2` a `test_t6` | caixa, acento, par de palavras, frontmatter, lista encurtada, detector trocado | passou |
| CA-3 projeto que não é o Forge segue igual | `test_t8_projeto_segue_como_hoje` | termo e lista ilegível num projeto | passou |
| CA-4 lista ilegível recusa | os quatro `test_t7_*` | JSON quebrado, vazia, ausente, git que falha, detector ausente | passou |
| CA-5 a mensagem diz o que houve e o próximo passo | sonda à mão | recusa por termo e por lista ilegível | passou na recusa por termo; falta o próximo passo na ilegível (A1) |

## Cenários e resultado real
- `python3 -m unittest tests.test_publicar_termos`: 16 testes, OK.
- Mensagem da recusa por termo: `termos: linha 13 do parecer com termo proibido; o PR é público: descreva sem o nome (R-NEUTRO)`.
- Mensagem da recusa por lista ilegível: `termos: lista de termos proibidos ou detector dela ilegível (ValueError); sem conferir, não publica (R-NEUTRO)`.
- Falso positivo: o detector com a lista da branch (12 entradas) não acusa nenhum de 4352 pareceres do repositório, nem a URL do repositório e do PR.
- `bin/forge-mutante --cobertura --base 3239cbb1eb68`: as 7 condições mudadas têm mutante declarado; a soma das listas tem o oitavo.
- Limite, só lido no código: num clone sem a ref remota da develop, vale apenas a lista da ferramenta que roda.

## Vermelho antes do verde
`forge-testes --vermelho 3239cbb1eb68a6efa0fc2e3b970b56f2466e58e1 --modulos test_publicar_termos`:

```
vermelho: base=3239cbb1eb68 head=813ffa6c9cba módulos=test_publicar_termos (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-publicar-termos.md
mantidos no HEAD: tests/mutantes/v049-publicar-termos.json, tests/test_publicar_termos.py
contagem: não prova (passa na base)=3; prova (asserção)=13
```

Os 3 que passam na base são os de comportamento que não muda (texto neutro, palavra parecida e projeto).

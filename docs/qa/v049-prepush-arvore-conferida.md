---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 74ce0986ab4d1888bdd93ce0da27e135f0d97e07
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (E1.3910, PR 1723)

afrouxamento real: não. Nos estados sondados, não há caso em que a base recusava a prova ou o envio curto, ou rodava mais testes, e o head deixou de fazê-lo: o que mudou só acrescenta recusa. O envio comum ficou igual.

Reprovado por um ponto só, de declaração de mutante (A1). Não há defeito de comportamento. O conserto é na spec de `tests/mutantes/`, sem mexer no gancho.

- ci: 74ce0986ab4d1888bdd93ce0da27e135f0d97e07 verde

## Achados
- A1 (bloqueante) .githooks/pre-push:289 · linha de guarda nova sem mutante declarado: a que responde "não limpa" quando há mudança. Falta o mutante dela em tests/mutantes/, com o teste que o mata (R-QA).

## Detalhe do achado
Pela leitura, `tests.test_pre_push_arvore_conferida.Funcoes.test_arquivo_mudado_preparado_ou_novo_nao_e_limpa` deve cair sob esse mutante; a prova é a rodada de mutação no CI, depois de declarado. As demais linhas de guarda do delta têm mutante nas duas specs.

## Perguntas do brief
- **O envio comum fica igual?** Sim. Código de saída, testes rodados (nenhum), provas (nenhuma) e texto do gancho, iguais aos da base nos 17 estados sondados.
- **O modo dos afetados cai na suíte inteira quando não consegue conferir?** Sim, quando não consegue ler o índice ou os caminhos: índice ilegível, entrada marcada, conflito, e falha na leitura do índice, do diff ou da lista de arquivos novos. Se só a leitura do estado (`status`) falha, o plano dirigido roda, porque os caminhos foram lidos pelos outros comandos, e nenhuma prova é gravada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Envio comum igual | CT-1, `test_envio_leve_le_a_arvore_sem_sair_do_projeto` | nenhum teste local, nenhuma prova | passou |
| Na dúvida, árvore não é limpa | CT-2, casos de `Funcoes` | índice ilegível, marca, `status` que falha | passou |
| Afetados caem na suíte inteira | CT-3 | caminhos não conferidos | passou |
| Na dúvida, não vira prova | CT-4, casos de `Envio` | marca, mudança, arquivo novo | passou |
| Na dúvida, sem envio curto | CT-5 | árvore provada mais parecer | passou |
| Um mutante por linha de guarda | leitura das specs contra o delta | linhas de guarda do delta | **falhou (A1)** |

## Cenários e resultado real
**Sondas** em repositório de brinquedo, com o gancho da base e o do head no mesmo estado. Estados: limpo, arquivo novo, mudado, preparado, apagado, intenção de adicionar, cada marca de índice (sozinhas, juntas, com e sem mudança), conflito, índice ilegível e falha simulada em cada uma das quatro leituras.

- CT-1 (modo padrão): saída igual à da base em todos os estados.
- CT-3 (`afetados`): árvore limpa roda só os afetados e grava `.dirigida`, como antes. Arquivo novo, mudado, preparado ou apagado: afetados, sem prova. Marca, conflito, índice ilegível e falha na leitura do índice: suíte inteira, sem prova. Falha no diff ou na lista de novos, sobre árvore limpa: suíte inteira.
- CT-4 (`1`): árvore limpa grava `.verde`; marca, índice ilegível e falha na leitura do índice ou do estado não gravam. Falha no diff ou na lista de novos não impede a prova: a conferência da árvore não usa essas duas leituras e a suíte inteira rodou sobre árvore limpa.
- CT-5: árvore limpa mais commit de parecer segue pelo envio curto; marca, índice ilegível, conflito e falha na leitura do índice ou do estado tiram do envio curto. No brinquedo as classes curtas não existem, então o que se observa é a decisão, não o resultado delas.

**Vermelho antes do verde** (`bin/forge-testes --vermelho d1d3b3e8696ec7dbe403a56bdc9c612c975a1281 --modulos test_pre_push_arvore_conferida`), rc 0:

```
vermelho: base=d1d3b3e8696e head=da2af39cb03f módulos=test_pre_push_arvore_conferida (restrito por --modulos)
revertidos à base: .githooks/pre-push, bin/forge-testes, changelog.d/v049-prepush-arvore-conferida.md, docs/reviews/v049-prepush-arvore-conferida.md, docs/security/v049-prepush-arvore-conferida.md
mantidos no HEAD: tests/mutantes/v049-prepush-arvore-conferida-2.json, tests/mutantes/v049-prepush-arvore-conferida.json, tests/test_pre_push_arvore_conferida.py
contagem: prova (asserção)=14
```

Os 14 casos passam no head (o head testado só difere do `commit:` por dois pareceres) e falham na base por asserção.

**Análise do shell:** `shellcheck .githooks/pre-push`, rc 0.

**CI do head de código:** suíte em dez partes, teto de pulados, instalação, verificações longas e as duas specs de mutação com sucesso. Suíte e mutação não foram rodadas aqui.

**Acessibilidade e permissões:** n/a (gancho de linha de comando, sem tela).

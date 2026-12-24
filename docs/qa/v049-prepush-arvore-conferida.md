---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 960fe5eadd47aa4dc59a8a5f4089a70a33f01f7a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (E1.3930, PR 1723)

afrouxamento real: não. O delta só declara um mutante; o gancho e os testes são os do parecer anterior, em que, nos estados sondados, não houve caso em que a base recusava a prova ou o envio curto, ou rodava mais testes, e o head deixou de fazê-lo.

Aprovado. O A1 do parecer anterior (E1.3910, em `74ce0986a`) fechou. Delta lido: `74ce0986a..960fe5ead`; fora os pareceres, muda só `tests/mutantes/v049-prepush-arvore-conferida-2.json`.

- ci: 960fe5eadd47aa4dc59a8a5f4089a70a33f01f7a verde

## A1: fechado
- O mutante novo troca a guarda de `.githooks/pre-push:289` (árvore com mudança não é limpa) por uma que aceita sempre, e aponta `tests.test_pre_push_arvore_conferida.Funcoes.test_arquivo_mudado_preparado_ou_novo_nao_e_limpa`.
- Prova: no head de código, o check-run `mutação (specs do diff) (tests/mutantes/v049-prepush-arvore-conferida-2.json)` (159560358164) terminou com sucesso, e o passo reprova mutante sobrevivente. O da outra spec (159560358338) também.

## Cobertura das guardas em shell do diff
`bin/forge-mutante --cobertura --base d1d3b3e8696ec7dbe403a56bdc9c612c975a1281`, rc 0, todas cobertas no `.githooks/pre-push`: linhas 282, 283, 287, 288, 289, 301, 302, 303, 438, 457, 575 e 726. Conferido também à mão contra o diff: não sobra linha de guarda sem mutante. `bin/forge-mutante --conferir --base d1d3b3e8696ec7dbe403a56bdc9c612c975a1281`: os trechos estão no lugar. O `bin/forge-testes` do diff só acrescenta um módulo a uma lista, sem condição.

## Perguntas do brief
- **O envio comum fica igual?** Sim, segue do parecer anterior: o gancho não mudou.
- **O modo dos afetados cai na suíte inteira quando não consegue conferir?** Sim, quando não consegue ler o índice ou os caminhos, como no parecer anterior. Se só a leitura do estado falha, o plano dirigido roda e nenhuma prova é gravada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Envio comum igual | CT-1, `test_envio_leve_le_a_arvore_sem_sair_do_projeto` | nenhum teste local, nenhuma prova | passou |
| Na dúvida, árvore não é limpa | CT-2, casos de `Funcoes` | índice ilegível, marca, `status` que falha, mudança | passou |
| Afetados caem na suíte inteira | CT-3 | caminhos não conferidos | passou |
| Na dúvida, não vira prova | CT-4, casos de `Envio` | marca, mudança, arquivo novo | passou |
| Na dúvida, sem envio curto | CT-5 | árvore provada mais parecer | passou |
| Um mutante por linha de guarda | cobertura e specs no CI | linhas de guarda do diff | passou |

## Rodado aqui
- `python3 -m unittest tests.test_pre_push_arvore_conferida`: 14 casos, OK.
- `shellcheck .githooks/pre-push`: rc 0.
- `bin/forge-testes --vermelho d1d3b3e8696ec7dbe403a56bdc9c612c975a1281 --modulos test_pre_push_arvore_conferida`, rc 0 (o head testado só difere do `commit:` pelo parecer de review):

```
vermelho: base=d1d3b3e8696e head=4cb4c08ba88d módulos=test_pre_push_arvore_conferida (restrito por --modulos)
revertidos à base: .githooks/pre-push, bin/forge-testes, changelog.d/v049-prepush-arvore-conferida.md, docs/qa/v049-prepush-arvore-conferida.md, docs/reviews/v049-prepush-arvore-conferida.md, docs/security/v049-prepush-arvore-conferida.md
mantidos no HEAD: tests/mutantes/v049-prepush-arvore-conferida-2.json, tests/mutantes/v049-prepush-arvore-conferida.json, tests/test_pre_push_arvore_conferida.py
contagem: prova (asserção)=14
```

Suíte e mutação não foram rodadas aqui. **Acessibilidade e permissões:** n/a (gancho de linha de comando, sem tela).

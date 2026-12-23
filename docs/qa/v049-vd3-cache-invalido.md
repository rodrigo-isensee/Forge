---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-cache-invalido
commit: bfd7d9273d463044109eddf3c2406e2e3ac84a6b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049 (PR 1670, cache inválido na VD-3)

Etapa E1.3433, sobre a entrega E1.3430. Base `develop` em c304887d06ba6010169b8d7e656938f5633d3d88. Aprovado, sem afrouxamento real visto.

- ci: bfd7d9273d463044109eddf3c2406e2e3ac84a6b verde

Run 51261867590: suíte 3.12 nas 10 partes, teto de pulados, instalação, verificações longas, `bateria (python 3.14)` e os jobs de mutação das seis specs do diff, todos com sucesso.

## Achados
- A1 (recomendado) bin/forge-check:2928 · Nenhum teste faz o git de `<P>` levantar `OSError`: o teste do git ilegível cobre só prazo vencido e saída fora do UTF-8. Tirar `OSError` da tupla não derrubaria teste (visto pela leitura, não rodado).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cache inválido não derruba a prova de outro, no topo, no meio e no fim | diferencial próprio; `test_invalido_no_topo_no_meio_e_no_fim` | posição na lista | passou |
| Inválido sozinho avisa, nunca aprova calado | diferencial próprio; `test_invalido_sozinho_avisa_nunca_cala` | nenhum cache válido | passou |
| Arranjo legítimo não passa a bloquear nem a sair com erro | diferencial próprio (vazio, `{}`, `null`, em dia, outra versão, consulta desligada) | sem prova de atraso | passou |
| Os testes novos falham contra a develop | `forge-testes --vermelho` | n/a | passou: 9 provam |

## Diferencial próprio (0.50.4, develop e este head)
Sonda minha, pela `avaliar_versao` (`cmd=pr`), com três caches na ordem de leitura: projeto (topo), clone em `.forge/wt` (meio) e pasta marcada dentro do clone (fim). Cada posição recebe 25 conteúdos (ausente, atraso provado, correção, legítimos e inválidos, entre eles pasta, link quebrado, link longo e fila), com 12 deles nas outras duas. São 6480 casos, no Python 3.12.16 e no 3.14.4.

Condições conferidas no head, com zero violação nos dois:
- nenhuma exceção;
- todo caso com atraso provado bloqueia, em qualquer posição do inválido;
- nenhum bloqueio sem cache que prove atraso;
- inválido sem prova nunca fica calado;
- nenhum bloqueio da 0.50.4 nem da develop se perde;
- sem cache inválido, o veredito é idêntico ao da develop;
- nenhum silêncio novo contra a develop.

| Veredito (develop → head) | 3.12 e 3.14 |
|---|---|
| erro interno → aviso | 1204 |
| erro interno → bloqueio | 186 |
| aviso → bloqueio | 186 |
| aviso → aviso | 4066 |
| bloqueio → bloqueio | 784 |
| silêncio → silêncio | 54 |

Contra a 0.50.4 nenhum bloqueio se perde. Os ganhos de bloqueio e de aviso vêm da lista de caches, já na develop, e deste conserto.

A sonda não varia o marcador, o git de `<P>` nem o clone do Forge; esses arranjos ficam com os testes do módulo e com as sondas dos pareceres de review e de segurança.

## Vermelho antes do verde
`bin/forge-testes --vermelho c304887d --modulos test_vd3_sem_marca`, rodado no head da branch (só pareceres por cima do código):

```text
vermelho: base=c304887d06ba head=17d3954175cd módulos=test_vd3_sem_marca (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-vd3-cache-invalido.md, docs/reviews/v049-vd3-cache-invalido.md, docs/security/v049-vd3-cache-invalido.md
contagem: não prova (passa na base)=53; prova (asserção)=1; prova (exceção)=8
```

Os 9 que provam são os 9 da classe `ConteudoInvalido`. No head, os 62 testes do módulo passam no 3.12.16 e no 3.14.4.

## Mutantes
Valem os jobs de mutação do CI no head, como manda o brief; não rodei a mutação à mão. `bin/forge-mutante --cobertura --base c304887d` não lista linha sem mutante. As cláusulas `except` mudadas, que a checagem não conta como condição, têm mutante nas duas specs novas, conferido por leitura.

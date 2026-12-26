---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-nome-com-controle
commit: 2c9a7e7c2c353f63cb6c72c32d6b02219182cf46
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, nomes escapados nas listas do `forge atualizar` (E900.412, PR 1806)

Aprovado. Afrouxamento real: não (a decisão de recusar ou seguir não muda, e nenhuma regra, trava ou teste existente mudou; o aviso de configuração e hooks passa a alcançar também o nome com acento, que a develop deixava de fora).

- ci: 2c9a7e7c2c353f63cb6c72c32d6b02219182cf46 verde

Lido pelos check-runs do commit: suíte, instalação, catraca e a mutação da spec do diff concluídas com sucesso.

## Achados
- A1 (recomendado) bin/forge-atualizar:290 · Saída latin-1 e nome fora dele nos trazidos: UnicodeEncodeError depois do merge local. Com quotepath padrão a develop não falhava; com false, falhava igual. Já é ideia gravada: sem cartão novo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Métrica da E900.406: não salvas sem controle cru | `test_nao_salvas_saem_escapadas` e sonda, lista 1 | ESC, quebra de linha, direção, separador, C1, DEL, byte inválido | passou |
| Idem, repositório interno | `test_repositorio_interno_sai_escapado` e sonda, lista 2 | os mesmos | passou |
| Idem, trazidos da develop | `test_trazidos_saem_escapados_e_inteiros` e sonda, lista 3 | os mesmos; nome com espaço na ponta | passou |
| Idem, aviso de configuração e hooks | `test_aviso_dos_trazidos_sensiveis_sai_escapado` e sonda do aviso | pasta `.claude/` e `x/hooks/` | passou |
| Acento sai como é | os de cima | acento e emoji | passou |
| Quarta lista (conflito) igual à develop | sonda, lista 4, nas duas árvores | nome com acento, ESC e marca de direção | passou (saída idêntica) |

## Cenários e resultado real

### Ponta a ponta em projeto de brinquedo, develop 1ab26affc ao lado do head
O `bin/forge-atualizar` (o que o `forge atualizar` chama) rodou inteiro num terminal, pelo lançador dos testes, com `claude` e `gh` falsos, publicado e remoto locais e HOME temporário. O Forge instalado não foi tocado; o `gh` falso não recebeu chamada.

| Cenário | Develop | Head |
|---|---|---|
| Lista 1, 12 nomes | ESC, tab, BEL, DEL, C1, marcas de direção e separadores crus; a quebra de linha parte o item em dois | nenhum cru; 12 itens de uma linha; árvore intacta |
| Lista 2, 7 nomes | ESC, marca de direção e separador crus | nenhum cru |
| Lista 3, 12 nomes | entre aspas, em códigos octais | escapados, acento e emoji como são |
| Aviso | só os de `x/hooks/`; os de `.claude/` entre aspas ficavam fora | os dez, numa linha |
| Lista 4, conflito | códigos octais do git | igual à develop, byte a byte; `resolver_conflito` sem mudança |
| `LANG=C` | saiu 0 | saiu 0 |

### Saída que não é UTF-8 (não bloqueia)
Medido chamando `integrar_develop` com a saída em latin-1. Nome com acento do próprio latin-1: passa nas duas árvores. Nome fora do latin-1: o head falha com o merge local já feito. Não bloqueia porque exige locale antigo não UTF-8, nome fora dele e a develop avançando no meio da atualização; o merge fica feito e nada se perde. Em UTF-8 e em `LANG=C` não há diferença. O fluxo inteiro em latin-1 não foi reproduzido: a simulação por `PYTHONIOENCODING` derruba antes a leitura da saída dos processos filhos, nas duas árvores.

### Vermelho antes do verde
```text
vermelho: base=1ab26affc789 head=e7b4b2503891 módulos=test_atualizar_nome_na_recusa (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v052-atualizar-nome-com-controle.md, docs/reviews/v052-atualizar-nome-com-controle.md, docs/security/v052-atualizar-nome-com-controle.md
mantidos no HEAD: tests/mutantes/v052-atualizar-nome-com-controle.json, tests/test_atualizar_nome_na_recusa.py
tests.test_atualizar_nome_na_recusa.Nomes.test_aviso_dos_trazidos_sensiveis_sai_escapado · H=ok · B=erro · prova (exceção)
tests.test_atualizar_nome_na_recusa.Nomes.test_nao_salvas_saem_escapadas · H=ok · B=falha · prova (asserção)
tests.test_atualizar_nome_na_recusa.Nomes.test_repositorio_interno_sai_escapado · H=ok · B=falha · prova (asserção)
tests.test_atualizar_nome_na_recusa.Nomes.test_trazidos_saem_escapados_e_inteiros · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3; prova (exceção)=1
```

### Testes do diff e mutantes
- Os oito módulos do `forge atualizar` no head: `Ran 248 tests` e `OK (skipped=3)`; os três pulados são de ancestralidade de processo, que o sandbox não permite, e rodam no CI.
- Mutantes: a rodada local não executou (`CPU estrangulada no cgroup. Nada foi executado`, em várias tentativas). A prova é o check-run `mutação (specs do diff) (tests/mutantes/v052-atualizar-nome-com-controle.json)` do commit revisado, com sucesso.
- Cobertura da spec (`bin/forge-mutante --cobertura --base 1ab26affc`): as duas condições mudadas saem `coberta` (`bin/forge-atualizar:62` e `:285`); os quatro pontos de impressão também têm mutante declarado.

## Limites
Acessibilidade: não se aplica (sem tela). Linux apenas. A sonda é de rascunho e não entrou no repositório.

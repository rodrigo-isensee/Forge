---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-envio-parecer-copia-write
commit: bce5d59d3e47369be5436584a56547c74b81bcc0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1465, E1.2051)

1.ª rodada, lista completa. Diff contra o Base-sha c61cbc5a9: 4 arquivos (item 2 de `skills/briefs-e-conferencia/envio-de-parecer.md`, a classe `ReceitaDaCopiaPorWrite` em `tests/test_publicar_sonda_s1.py`, a spec `tests/mutantes/v049-envio-parecer-copia-write.json` e o fragmento de changelog). Sem código de produção e sem guarda de código: só texto de receita e o teste que o prende.

- ci: bce5d59d3e47369be5436584a56547c74b81bcc0 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2039-a: a cópia do `publicar` nasce pelo Write, nunca por `cp` | `ReceitaDaCopiaPorWrite.test_copia_nasce_pelo_write_nunca_por_cp` | item 2 presente uma só vez e citando o caminho da cópia | passou (H ok, base falha) |
| E1.2039-b: a cópia nasce em chamada própria, separada de outro Write | `ReceitaDaCopiaPorWrite.test_copia_em_chamada_propria` | idem | passou (H ok, base falha) |
| Controle: a regra de ancestralidade do `publicar` não mudou | `SondaS1` (2 testes) | head com código depois / parecer de outro portão | passou (não prova: passa na base, como deve) |

## Vermelho antes do verde
`bin/forge-testes --vermelho c61cbc5a90b03c3867e05667c1ef8ba3a927eb22 --modulos tests.test_publicar_sonda_s1`, saída 0:
```
vermelho: base=c61cbc5a90b0 head=aae034719f3f módulos=test_publicar_sonda_s1 (restrito por --modulos)
tests.test_publicar_sonda_s1.ReceitaDaCopiaPorWrite.test_copia_em_chamada_propria · H=ok · B=falha · prova (asserção)
tests.test_publicar_sonda_s1.ReceitaDaCopiaPorWrite.test_copia_nasce_pelo_write_nunca_por_cp · H=ok · B=falha · prova (asserção)
tests.test_publicar_sonda_s1.SondaS1.test_head_com_codigo_depois_recusa · H=ok · B=ok · não prova (passa na base)
tests.test_publicar_sonda_s1.SondaS1.test_head_com_parecer_de_outro_portao_aceito · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=2
```
Módulo inteiro no head: `Ran 4 tests ... OK`.

## Mutante declarado (arquivo `tests/mutantes/v049-envio-parecer-copia-write.json`, 1 mutante)
Conferido contra o diff: a única guarda mudada é a frase nova do item 2; o mutante a remove inteira, então há um mutante por guarda. Cobertura por `--cobertura` não se aplica (nenhuma condição de código mudou).

1. `bin/forge-mutante tests/mutantes/v049-envio-parecer-copia-write.json` recusou de novo pelo semáforo: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Sem veredito por essa via.
2. Troca à mão, a mesma da spec (`de` -> `para` lidos do JSON, uma ocorrência exata, aplicada por script literal no arquivo da receita), depois os 2 testes de `ReceitaDaCopiaPorWrite`:
   `FAILED (failures=2)`: `test_copia_em_chamada_propria` falhou (`'em chamada própria, separada de qualquer outro Write' not found`) e `test_copia_nasce_pelo_write_nunca_por_cp` falhou (`'nunca por `cp`, que a M9.1 recusa' not found`). Os dois morreram.
3. Arquivo restaurado por `git checkout -- skills/briefs-e-conferencia/envio-de-parecer.md`; `git status` limpo; os 2 testes voltam a `OK`.

Veredito: o mutante morreu (feito à mão, por recusa do semáforo; não é a saída da ferramenta).

## Suíte e CI
Suíte inteira só no CI do PR: o `gh pr checks 1465` do head de código mostra verde, incluindo `suíte (python 3.12, partes 1 a 10/10)`, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `teto de pulados`, `catraca` e `catraca (conferência)`; só `bateria (espera parecer)` está pendente, como previsto.

## Cenários e resultado real
- Receita editada só no item 2; os demais itens (1, 3 a 6) intactos no diff. A frase nova não traz forma de chave, termo de stack nem ID curto de mutante.
- Fronteira da guarda de suíte vazia: `item_2()` afirma exatamente 1 linha começando com `2. ` e o caminho da cópia; receita renomeada ou item 2 perdido derruba o teste, nunca passa sem ler.
- Teste de texto exato: reescrever a frase com outras palavras derruba o teste; é a intenção de proteger a instrução, sem afrouxar.
- Acessibilidade, E2E e permissões de usuário: n/a (mudança de documento de processo, sem interface). Janela de carga: n/a (sem E2E nem medida de velocidade); a carga da máquina só impediu o semáforo do mutante.

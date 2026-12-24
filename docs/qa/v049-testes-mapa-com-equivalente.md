---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-com-equivalente
commit: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, mapa da spec com mutante equivalente sem testes (E1.3552, parecer E1.3696, PR 1704)

- ci: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b verde

Check-runs do próprio sha lidos pela API: 10 partes da suíte, mutação das specs do diff, catraca e teto de pulados em success; os pulados são os jobs de push na develop e a cobertura informativa.

Afrouxamento real: **não**. Nenhuma regra, trava ou teste protegido muda. O que estreita é a seleção de testes afetados: 20 specs que caíam na suíte completa passam aos módulos citados mais `test_forge_mutante`. A suíte inteira segue no CI do PR, e nenhum workflow chama o `forge-testes`.

## Critério → teste → resultado
Critérios tirados do brief e do escopo da E1.3552 (correção sem especificação nova).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 equivalente sem testes não puxa a suíte completa | `SpecComEquivalente.test_equivalente_sem_testes_mapeia_pelos_demais` | justificativa de 20 caracteres, antes e depois do mutante comum | passou; falha na base |
| CA-2 equivalente falso segue sem mapa | `test_equivalente_falso_nao_escapa` | 19 caracteres, só espaços nas pontas, tipo errado, chave errada | passou |
| CA-3 equivalente com testes segue no mapa | `test_equivalente_com_testes_segue_no_mapa` | `testes` nulo, número, texto, id fora do padrão | passou |
| CA-4 spec malformada segue puxando | `test_so_equivalentes_ou_lista_vazia_segue_sem_mapa`, `test_mutante_que_nao_e_objeto_segue_sem_mapa` | lista vazia, só equivalentes, item que não é objeto | passou |
| CA-5 os sete mutantes morrem neste head | job de mutação do CI | uma troca por operando e uma na compreensão | 7 de 7 |

## Cenários e resultado real

### Vermelho antes do verde
`bin/forge-testes --vermelho 66bf0d2740f241466198596926313ef2b2534621 --modulos test_forge_testes`, no head d9111df91185 (mesmo código do sha revisado; depois dele só pareceres):

```
vermelho: base=66bf0d2740f2 head=d9111df91185 módulos=test_forge_testes (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-testes-mapa-com-equivalente.md, docs/reviews/v049-testes-mapa-com-equivalente.md, docs/security/v049-testes-mapa-com-equivalente.md
tests.test_forge_testes.SpecComEquivalente.test_equivalente_sem_testes_mapeia_pelos_demais · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (asserção)=1
```

Os outros 4 testes da classe passam na base porque guardam a falha fechada que já valia; quem os prova são os mutantes abaixo.

### Mutantes
CI, job 159183856120 (merge d9137ec0c de 5b17b77eb na base 66bf0d274), `base=66bf0d2740f241466198596926313ef2b2534621`, spec `tests/mutantes/v049-testes-mapa-com-equivalente.json`. Saída resumida por guarda, sem o ID curto:

| Guarda barrada pelo mutante | Linha de `bin/forge-testes` | Veredito |
|---|---|---|
| o equivalente sem testes não conta no mapa | 676 | morreu |
| só objeto é equivalente | 667 | morreu (erro do teste sob o mutante) |
| o equivalente com testes segue no mapa | 667 | morreu |
| a justificativa é texto | 667 | morreu (erro do teste sob o mutante) |
| a justificativa tem 20 ou mais caracteres | 667 | morreu |
| os espaços das pontas não contam | 668 | morreu |
| 20 caracteres bastam | 668 | morreu |

Localmente, `bin/forge-mutante` foi recusado nas 2 tentativas pelo teto da máquina (CPU estrangulada no cgroup, rc=2, nada executado); vale a rodada do CI.

`bin/forge-mutante --cobertura --base 66bf0d2740f241466198596926313ef2b2534621`: rc=0, linhas 667 e 676 como `coberta`; a 668 é continuação da condição da 667. Lista conferida contra o diff: não há linha de guarda sem mutante.

### Sondagem independente do código
- 2.077 specs do repositório: sem mapa 21 na base e 1 no head (`v0478-fechar-checks.json`); 20 ganharam mapa e nenhuma que já tinha mapa mudou de valor. Bate com a métrica do PR.
- 33 equivalentes sem `testes` no repositório: todos reconhecidos pelo mapa.
- O predicado usa a mesma regra de texto e tamanho do `validar_spec` do `forge-mutante` (conferido por leitura).
- Sem mapa (None), sem exceção: `mutantes` nulo, texto, objeto ou número; raiz que não é objeto; JSON truncado; bytes fora de UTF-8; `testes` em texto; objeto vazio.

Permissões e acessibilidade: não se aplicam (ferramenta de linha de comando, sem tela).

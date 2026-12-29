---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-classes-de-fonte
commit: 709aa9bb31e15528ae3fbe3783997da2350a316b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, o corte local mantém as classes que varrem a fonte (E900.566, PR 1918)

Aprovado. Nos 8 diffs do mapa, as falhas de varredura de fonte fora do plano caem de 8 para 0.

- ci: 709aa9bb31e15528ae3fbe3783997da2350a316b verde

CI lido por `gh pr checks 1918` e pelos check-runs do commit: concluídos, com sucesso ou pulados; `bateria` esperava o parecer.

afrouxamento real: não. O diff só soma classes ao plano cortado (`plano |= ...` em `corte_local`); a decisão de cortar, os tetos, a catraca e os hooks não mudam, e os testes existentes não foram editados. A catraca do CI passou sem rótulo.

## Critério → teste → resultado
| Critério (E900.566) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os 8 diffs do mapa, antes e depois | `--afetados --listar` em cada head | plano acima do limite local | antes 8 fora, depois 0 |
| Diff de fora não traz as classes | `test_diff_fora_nao_traz_nenhuma` | texto solto, `.github/`, `tests/dados/` | passou |
| Diff em pasta varrida traz as três do `test_forge` | `test_diff_em_pasta_varrida_leva_cada_classe_do_test_forge` | um só caminho na pasta | passou |
| Diff em teste ou spec traz a do mapa | `test_diff_em_teste_ou_spec_leva_a_classe_do_mapa_do_forge_check` | um só caminho | passou |
| Classe que não existe não derruba a ferramenta | `test_classe_que_o_modulo_nao_tem_fica_de_fora` e sonda | classe, módulo ausente e módulo ilegível | passou |
| Módulo inteiro no plano não repete a classe | `test_modulo_inteiro_no_plano_dispensa_a_classe` | módulo no diff | passou |

## Cenários e resultado real

### Os 8 diffs
`bin/` de `38ac85aab` (antes) e de `709aa9bb3` (depois), rodados sobre cada head do mapa. A base é o ancestral comum com a `develop` da época. Nos 8, o plano foi cortado nas duas versões.

| Rodada do CI | Head | Classe que reprovou | Antes | Depois |
|---|---|---|---|---|
| 51584244317 | `7b0e2eb16` | `MapaDoForgeCheck` | fora | dentro |
| 51585437163 | `7653600c4` | `SaidaSanitizada` | fora | dentro |
| 51589561210 | `7b40be1fa` | `SaidaSanitizada` | fora | dentro |
| 51589533898 | `e8cafceda` | `SaidaSanitizada` | fora | dentro |
| 51608444915 | `ca2f3053d` | `TmpdirComRecuo` | fora | dentro |
| 51888531149 | `684b7a7b2` | `NeutralidadeDoNucleo` | fora | dentro |
| 51893265222 | `1b106f703` | `NeutralidadeDoNucleo` | fora | dentro |
| 51977606956 | `9afb782ca` | `NeutralidadeDoNucleo` | fora | dentro |

A medida é a presença da classe no plano; os testes antigos desses heads não foram executados. As quatro classes somam 17 testes no head revisado.

### Sonda
Raiz temporária sem os módulos: nenhuma classe. `test_forge.py` só com `SaidaSanitizada`: só ela. `test_forge.py` com erro de sintaxe: nenhuma, sem exceção.

### Testes
`python3 -m unittest tests.test_forge_testes_corte_barato`: 15 testes, OK. A suíte é a do CI.

### Nota
`NeutralidadeDoNucleo` também lê `.github/`, que não está em `PASTAS_VARRIDAS`: diff só de `.github/` não traz a classe. É o recorte pedido pelo mapa e nenhuma das 8 falhas veio daí; não é achado.

## Vermelho antes do verde

`bin/forge-testes --vermelho 38ac85aab4c31a04c74fadeb08c6117a392c9165 --modulos test_forge_testes_corte_barato`

```
vermelho: base=38ac85aab4c3 head=709aa9bb31e1 módulos=test_forge_testes_corte_barato (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-classes-de-fonte.md
contagem: não prova (passa na base)=12; prova (asserção)=3
```

Provam: `test_as_quatro_existem_no_repositorio`, `test_diff_em_pasta_varrida_leva_cada_classe_do_test_forge` e `test_diff_em_teste_ou_spec_leva_a_classe_do_mapa_do_forge_check`. Nenhum cai no head.

## Mutantes

`bin/forge-mutante --cobertura --base 38ac85aab4c31a04c74fadeb08c6117a392c9165`: as três linhas de condição mudadas (`bin/forge-testes`, 539, 541 e 543) saem `coberta`; a chamada em `corte_local` também tem mutante na spec. A rodada é a do CI deste commit (`mutação (specs do diff)` passou em `tests/mutantes/v052-testes-classes-de-fonte.json`); não rodei mutantes aqui.

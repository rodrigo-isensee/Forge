---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-sem-compilado-velho
commit: 5d7348377ec744a3989dbaff3d6b40d90600bb02
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052-mutante-sem-compilado-velho (PR 1812, E900.465)

Aprovado, com um achado recomendado.

afrouxamento real: não

- ci: 5d7348377ec744a3989dbaff3d6b40d90600bb02 verde

Lido com `gh api .../commits/5d7348377ec744a3989dbaff3d6b40d90600bb02/check-runs`: suíte nas 10 partes, mutação da spec do diff, instalação, bateria e catraca concluídas com sucesso.

## Achados
- A1 (recomendado) tests/test_mutante_compilado_velho.py:113 · o teste do trecho só confere a chamada de `gravar`; em `bin/forge-mutante:1306` o `git apply` regrava o arquivo numa pasta que nada compila, e a data não tem efeito observável. Fundir ou tirar o teste, o mutante dele e a troca.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| o caso forçado sobrevive na develop e morre no head | `test_mutante_do_mesmo_tamanho_e_segundo_do_controle_morre` | mesmo tamanho e mesmo segundo | passou |
| o original restaurado não roda o compilado do mutante | `test_original_restaurado_nao_usa_o_compilado_do_mutante` | restauração entre pares | passou |
| o comando segue igual para quem usa | sonda em projeto de brinquedo, develop x head | trocas múltiplas, `--processos 4`, `--ids`, `--conferir --trecho` | passou |
| teste que olha a idade do arquivo | sonda em projeto de brinquedo | arquivo mutado com menos de um dia | muda o resultado (abaixo) |

## Cenários e resultado real
**Caso forçado.** O mesmo teste, apontado para a ferramenta de cada revisão: na develop, o mutante sai `sobreviveu` (código 1); no head, `morreu` (código 0).

**Vermelho antes do verde** (`bin/forge-testes --vermelho 527d3b81b30ba68f94150077306ebb35d3f92896 --modulos test_mutante_compilado_velho`, rc=0):

```
vermelho: base=527d3b81b30b head=d7f0d4b823ae módulos=test_mutante_compilado_velho (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-sem-compilado-velho.md, docs/security/v052-mutante-sem-compilado-velho.md
mantidos no HEAD: tests/mutantes/v052-mutante-sem-compilado-velho.json, tests/test_mutante_compilado_velho.py, tests/test_testes_tocados.py
tests.test_mutante_compilado_velho.CompiladoVelho.test_mutante_do_mesmo_tamanho_e_segundo_do_controle_morre · H=ok · B=falha · prova (asserção)
tests.test_mutante_compilado_velho.CompiladoVelho.test_original_restaurado_nao_usa_o_compilado_do_mutante · H=ok · B=falha · prova (asserção)
tests.test_mutante_compilado_velho.CompiladoVelho.test_trecho_grava_pelo_mesmo_ponto · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```

O head da linha acima é o do parecer de segurança, que só soma documento ao head de código.

**Testes do diff:** os 3 do módulo novo e o teste do mapa em `tests/test_testes_tocados.py` passam.

**Linha de comando (brinquedo).** Mesma saída e mesmo código nas duas revisões para: mutante que morre, que sobrevive, trocas múltiplas que sobrevivem, que morrem juntas e que são inválidas porque um par morre sozinho, `--processos 4` com `--ids`, e `--conferir` com `--trecho` (inclusive a recusa de `--trecho` junto de spec).

**Idade do arquivo.** Muda, num caso: teste listado que exige o arquivo mutado recente. No brinquedo, o mutante sem efeito de comportamento sai `sobreviveu` na develop e `morreu` no head, porque a data gravada é de 2001. O corpo do PR declara a consequência e o critério de reversão. Na leitura por busca dos usos de data de arquivo em `bin/`, `hooks/` e `tests/`, não vi teste que dependa da idade de um fonte mutado.

**Mutantes.** A rodada local foi recusada por carga (CPU estrangulada no cgroup), uma tentativa; vale o check `mutação (specs do diff)` do CI no head de código, verde. `bin/forge-mutante --cobertura --base 527d3b81b30ba68f94150077306ebb35d3f92896` sai com rc=0, sem condição descoberta. A lista declarada cobre as três chamadas de gravação e a data que não se repete.

**Afrouxamento.** Nenhuma guarda, recusa, limite ou classe de veredito saiu ou mudou em relação à develop. Fora o caso da idade, o efeito é deixar de dar como sobrevivente o mutante que não rodou.

**Não verificado:** medido só em Linux; a suíte inteira fica no CI. Acessibilidade e E2E não se aplicam.

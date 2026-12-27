---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c88b351c464fb3451eaf14c8ec389027dccb3992
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: PR 1833, a limpeza decide pelo estado da cópia no instante de apagar (v049 E1.4107)

Reprovado: a releitura funciona, mas há cópia que a develop (70998aba) segura e este head apaga, e o PR não tem rótulo. Nenhum trabalho se perdeu no cenário achado (o conteúdo estava no PR mesclado).

- ci: c88b351c464fb3451eaf14c8ec389027dccb3992 verde

Lido no head antes dos commits de parecer dos outros portões: tudo verde, só o `bateria (espera parecer)` pendente.

## Achados

- A1 (bloqueante) bin/forge-copia:1189 · com o índice de commits danificado, a 1.ª leitura sem ele acusa e não lê com ele; após o PR mesclado, a develop segura e o head apaga (limpar e varrer, clone e worktree; reproduzido). Contraria o "só segura mais" do PR.
- A2 (recomendado) tests/test_forge_copia_rele_status.py:1 · o `forge-testes --vermelho` deste módulo sai "sem veredito" (executor sem registro na base); o vermelho só foi visto rodando o módulo à mão numa cópia da base.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Escrita durante a última consulta fica, nas duas vias | CT-01 | arquivo novo, mudado, commit, stash | passou |
| Cópia terminada de verdade segue saindo | CT-02 | sem escrita | passou |
| `varrer --seco` igual, entrada por entrada, e tempo | CT-03 | 116 linhas, limite de 20% do pedido | passou |
| Nada que a develop segura passa a sair, com índice danificado | CT-04 | erro de leitura do histórico | falhou (A1) |

## Cenários e resultado real

Tudo que apaga rodou só em pasta descartável, com `gh` falso. Na cópia real, só `varrer --seco`.

**CT-01 e CT-02.** Escrita posta logo depois de cada consulta ao `gh` ou à rede (9 no `limpar`, 13 no `varrer --apagar`), sem trocar função do programa.
- Clone, nas duas vias: no head, arquivo novo, arquivo mudado, commit, commit em outra branch, stash e stash com arquivo novo ficam, em qualquer das consultas. Na develop, o arquivo novo e o mudado postos na última consulta são apagados.
- Worktree, nas duas vias: arquivo novo, mudado e commit no HEAD ficam. Stash e commit em outra branch saem com a pasta, nas duas versões: ficam guardados no repositório principal (stash conferido lá depois de apagar).
- Sem escrita, a cópia sai nas quatro combinações de tipo e via, nas duas versões.

**CT-03.** Três rodadas alternadas, mesmas 116 linhas nas duas versões (34 sairiam, 81 ficam), nenhuma diferente.

| Rodada | develop (total, CPU) | head (total, CPU) | Total |
|---|---|---|---|
| 1 | 105,1 s, 33,1 s | 110,8 s, 41,2 s | +5,4% |
| 2 | 99,1 s, 32,7 s | 108,0 s, 40,6 s | +9,0% |
| 3 | 105,6 s, 32,1 s | 110,5 s, 40,4 s | +4,6% |

Janela de carga da rodada 3, pelo `cpu.stat` do cgroup (o `cpu.pressure` não existe): `usage_usec` 213778834246 a 214001540944 na develop e 214001540944 a 214193712415 no head; `nr_periods` 650008 a 651064 e 651064 a 652170. A contagem de estrangulamento não foi lida no início.

**CT-04.** Índice de commits gravado e depois danificado num commit anterior à branch: a develop recusa com "tem commit fora da origem"; o head diz que sairia (`--seco`) e apaga (`limpar` e `varrer --apagar`), em clone e em worktree. Causa: `ler_nos_dois` devolve a leitura sem o índice quando ela já acusa, e o erro da leitura com o índice, que segurava na develop, não é visto; a releitura com o sha do PR percorre menos histórico e não chega ao dano. Os testes do PR simulam o erro em toda leitura, e por isso não veem o caso. Sugestão conferida numa cópia descartável do programa (as quatro combinações voltam a ficar): ler sempre das duas formas e segurar com o erro de qualquer uma. O dono é o autor do PR.

## Vermelho, testes afetados e mutantes

```
vermelho: base=70998abab581 head=c88b351c464f módulos=test_forge_copia_rele_status (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-rele-status.md
test_forge_copia_rele_status · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
```

- À mão, o módulo com o `bin/forge-copia` da base: `Ran 13 tests`, `FAILED (failures=10, errors=20)` (contagem por subteste; 7 métodos caem).
- No head, `test_forge_copia_rele_status` e `test_testes_tocados`: `Ran 268 tests`, `OK (skipped=1)`.
- Mutantes: não rodados aqui (máquina carregada); no CI do head, os checks `mutação (specs do diff)` estão verdes. `bin/forge-mutante --cobertura --base 70998aba` lista as condições mudadas como cobertas ("declarado, não provado").

---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-isencao-qa
commit: 75740393653a62fbf3d10e266d32bbd12777299f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, entrega-isencao-qa (PR 1978, E900.900)

Base do diff: `1ffded2655c397acfcb1a4228fc03a21913189c2`. O `forge-check pr` deixa de imprimir a frase "isento de QA", e saem as duas funções que só serviam para imprimi-la.

- ci: 75740393653a62fbf3d10e266d32bbd12777299f verde

afrouxamento real: não · contra a develop só some uma linha do stderr; o código de saída e o stdout são iguais nos casos sondados, as regras de classe e de pareceres exigidos não mudam e nenhum consumidor das funções removidas ficou no repositório.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhum lugar diz "isento de QA" onde o QA é exigido | CT-01: `.md` em `hooks/` e em outros caminhos de controle, develop contra head | `.md` de controle fora da lista de documentos de controle | passou |
| Nenhum caso que exige QA deixa de exigir | CT-02: 14 entregas, 4 formas de chamada | classe T, N e C; 1 e 30 linhas | passou |
| O `.md` comum segue sem QA | CT-03: documento comum e `README.md` | classe T | passou |
| Nada mais consumia o que saiu | CT-04: busca no repositório e no carregamento dos hooks | chamador removido | passou |

## Cenários e resultado real

**Sonda (CT-01 a CT-03).** Repositórios descartáveis, com review aprovado e sem parecer de QA. Em cada um rodaram o `bin/forge-check` da develop e o do head: `pr` com `--base develop`, `pr` sem `--base`, `pr --previo` e `classe`.

| Entrega | Classe | QA exigido (develop e head) | Frase na develop | Frase no head |
|---|---|---|---|---|
| `.md` em `hooks/`, sozinho ou com documento comum | C | sim | sim | não |
| `.md` em `bin/`, `.githooks/`, `.claude/`, `tests/hooks/` | C | sim | sim | não |
| `.md` em `agents/` e em `docs/regras/` | C | sim | não | não |
| documento comum em `docs/` e `README.md` | T | não | sim | não |
| código, 1 linha | T | não | não | não |
| código, 30 linhas, com e sem documento | N | sim | não | não |
| `.py` em `hooks/` | C | sim | não | não |

Saída da sonda: `casos=14 rc_ou_stdout_diferentes=0 stderr_diferente_fora_da_frase=0`. Com o `.md` em `hooks/`, a develop imprimia a frase e, na mesma rodada, cobrava o parecer de QA; o head só cobra.

**CT-04.** A busca por `isencoes_d` fora do histórico e dos pareceres não acha chamador; os hooks carregam o `bin/forge-check` da própria raiz do plugin. A cópia vigente instalada também não tem hook que chame as funções. `docs/hooks.md` passa a descrever o que o código faz.

**Testes alterados.** `test_regra_unica` mantém os caminhos, soma `hooks/LEIAME.md` e passa a conferir os pareceres exigidos pela classe; ele passa na base, como se espera de um teste de comportamento preservado. O caso de diff vazio mudou de "sem isenção" para "exige QA", que é a classe N. `test_md_comum_com_review_e_sem_qa_passa` troca a espera da frase pela linha da classe T. Nenhuma marca de pulo entrou.

## Testes, vermelho, mutação e CI
- `python3 -m unittest tests.test_isencoes tests.test_pre_envio_brief`: `Ran 46 tests in 38.800s`, `OK`.
- `bin/forge-testes --vermelho 1ffded2655c397acfcb1a4228fc03a21913189c2 --modulos test_isencoes`:

```
vermelho: base=1ffded2655c3 head=75740393653a módulos=test_isencoes (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-entrega-isencao-qa.md, docs/hooks.md
mantidos no HEAD: tests/mutantes/v052-entrega-isencao-qa.json, tests/test_isencoes.py, tests/test_pre_envio_brief.py
tests.test_isencoes.IsencaoDoDiff.test_regra_unica · H=ok · B=ok · não prova (passa na base)
tests.test_isencoes.PrComIsencao.test_md_comum_com_review_e_sem_qa_passa · H=ok · B=falha · prova (asserção)
tests.test_isencoes.PrComIsencao.test_md_comum_sem_review_reprova_pela_r_review · H=ok · B=ok · não prova (passa na base)
tests.test_isencoes.PrComIsencao.test_md_de_controle_sem_qa_reprova · H=ok · B=ok · não prova (passa na base)
tests.test_isencoes.PrComIsencao.test_md_e_codigo_exigem_tudo · H=ok · B=ok · não prova (passa na base)
tests.test_isencoes.PrComIsencao.test_md_em_hooks_e_classe_c_e_nunca_isento · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (asserção)=2
```

- `bin/forge-mutante --cobertura --base 1ffded2655c397acfcb1a4228fc03a21913189c2`: saída 0, com 3 condições apagadas declaradas isentas em `tests/mutantes/v052-entrega-isencao-qa.json`. O diff não acrescenta linha de guarda; as três isenções conferem com o que saiu.
- Mutação: não rodada localmente, por ordem do brief. Vale o check `mutação (specs do diff)` do `commit:`, concluído com sucesso.
- CI do `commit:`: suíte nas 10 partes, teto de pulados, mutação, instalação, bateria e catraca com conclusão de sucesso. A suíte não foi repetida aqui.

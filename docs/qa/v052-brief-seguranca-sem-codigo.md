---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-seguranca-sem-codigo
commit: e48bdef3e23460d51bc2d37e2b52092ce6c02d60
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2027-01-02
---
# QA: v052 (PR 2126, item I-054)

## Achados
- A1 (recomendado) bin/forge-check:6468 · o título da lista "De outro papel" diz que o hook não deixa o papel gravar, mas nos itens de código o hook deixa e quem recusa é o limite do papel; o motivo em cada linha está certo. Teste de negócio: não (só texto).
- A2 (recomendado) bin/forge-check:11023 · há formas de declarar arquivo que a conferência nova não alcança e que seguem como na base; o detalhe vai no relatório da etapa. Teste de negócio: não (conferência interna).
- A3 (recomendado) bin/forge-check:11024 · sem a linha `arquivos:`, o brief que só cita o código para leitura é recusado e a mensagem não diz a saída (declarar a linha só com o que o papel grava). Teste de negócio: não (só mensagem).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Código e workflow declarados à segurança reprovam; antes passavam | matriz de briefs de mentira; `SeloDaSeguranca`, `EscritaDaSeguranca` | código e volta; um e vários arquivos; caminho absoluto da própria cópia | passou |
| Teste-oráculo, documentação de segurança e brief que só lê seguem aprovados | matriz; `test_o_que_e_dela_passa`, `test_brief_que_so_le_passa` | review, qa, merge, pr; sem `Tipo:` | passou |
| Pasta de pareceres de QA e de review segue com a resposta do hook | matriz | `docs/qa/`, `docs/reviews/` | passou |
| Os outros papéis respondem como na develop | matriz, 22 casos iguais à base; `test_nenhum_outro_papel_e_barrado_pela_regra` | código e volta | passou |
| Volta com achado em código, sem `arquivos:`, vai à lista de outro papel | sonda de volta; `VoltaDaSeguranca` | um achado só; vários juntos; com e sem linha `arquivos:` | passou |
| Para quem implementa e para os demais, a volta sai igual | sonda de volta em 6 outros papéis; `test_quem_implementa_recebe_o_achado_de_codigo` | todos os achados juntos | passou |

## Cenários e resultado real
Pedidos, briefs e pareceres de mentira em repositórios temporários, lidos pelo `forge-check brief` (e, na volta, gerados por `brief gerar --volta`) na base `bfc26bda4011fd0be267f880bddc01cf1aea3422` e no head. Nenhum selo nem medição contra o registro real.

- Matriz da segurança (brief de código): `bin/`, `src/*.ts`, `.github/workflows/`, `hooks/`, `tests/catraca.py`, `./setup.py` e caminho absoluto da própria cópia saem rc=0 na base e rc=1 no head. Teste-oráculo, teste comum, `docs/security/`, skill e papel saem rc=0 nos dois. `.githooks/`, `docs/qa/` e `docs/reviews/` saem rc=1 nos dois, com a mensagem do hook.
- Brief de volta com código na linha `arquivos:` ou entre crases: rc=0 na base, rc=1 no head. Volta gerada sem a linha: o achado em código ou workflow passa à lista "De outro papel", com o motivo, e o brief preenchido segue aprovado.
- Volta com achados juntos: saem do trabalho da segurança os de código e workflow; ficam os de `docs/security/`, teste-oráculo, teste comum, skill e papel. Para tech-lead, software-architect, qa-engineer, devops-engineer, agile-coach e node-backend, o Entregar sai igual ao da base.
- Achado em documento de segurança cujo texto cita código entre crases: a volta sai igual à base e o brief passa.
- O vermelho da volta 1 está resolvido: `tests/mutantes/v0433-integracao-4.json` não difere mais da base e o CI do head concluiu verde.

Testes tocados, à mão: 44 testes, rc=0.

Vermelho (`bin/forge-testes --vermelho bfc26bda4011fd0be267f880bddc01cf1aea3422 --modulos test_brief_seguranca_sem_codigo`, rodado como root):

```
vermelho: base=bfc26bda4011 head=e48bdef3e234 módulos=test_brief_seguranca_sem_codigo (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-seguranca-sem-codigo.md
contagem: não prova (passa na base)=5; prova (API ausente)=4; prova (asserção)=4
```

Vermelho da volta 1 (mesmo comando contra o head anterior `22b46e7d5f1109a0a75913c83479495bd08f8cf8`):

```
vermelho: base=22b46e7d5f11 head=e48bdef3e234 módulos=test_brief_seguranca_sem_codigo (restrito por --modulos)
contagem: não prova (passa na base)=9; prova (asserção)=4
```

Mutação: não rodada nesta máquina. Registro do CI do PR, jobs `mutação (specs do diff)`, com `base=bfc26bda4011fd0be267f880bddc01cf1aea3422` e `rev=f51d7f469d12f016e973411146dd8f252079754e` (junção de prova do PR, com a mesma árvore do head): SC-M1 a SC-M17, todos `morreu`. `forge-mutante --cobertura --base` (só lista): as linhas de guarda mudadas estão declaradas.

Afrouxamento real: não. A regra nova só acrescenta recusa: a resposta do hook vem primeiro e continua valendo, nenhum teste foi removido ou relaxado e nenhum caso da matriz passou de recusado a aceito. Na volta, o achado que sai do trabalho da segurança continua listado, com quem o recebe. O rótulo pedido pela catraca vem do arquivo protegido mudado.

Acessibilidade e permissões de tela: não se aplicam (linha de comando).

- ci: e48bdef3e23460d51bc2d37e2b52092ce6c02d60 verde
`gh pr checks 2126`: concluídos e verdes; pendentes só os que esperam o parecer ou o rótulo; pulados só os de push na develop e a cobertura informativa.
- suíte: python3 -m unittest tests.test_brief_seguranca_sem_codigo tests.test_forge_check_volta tests.test_brief_volta_do_autor tests.test_forge_mutante.ConferirTodas rc=0 módulos=test_brief_seguranca_sem_codigo,test_forge_check_volta,test_brief_volta_do_autor,test_forge_mutante

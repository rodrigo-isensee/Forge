---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-diz-a-causa
commit: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, o plano não perde teste e a mensagem diz a causa (PR 2080, E900.1655)

Base `33ea0f8cb1b0aa77720dc792d18e4f0f9c83d8d9`. O envio deste parecer muda só este arquivo.

`afrouxamento real:` não. Nenhum teste que rodava deixa de rodar e nenhuma rodada vermelha passa a sair 0. A ressalva de mensagem está no achado A1.

- ci: 7db2cb1c834523c2b4f66ee956c6cc194b9781d2 verde

## Achados
- A1 (recomendado) bin/forge-testes:1705 · classe só existente no HEAD e vermelha nele: a saída diz só "não existe na base" (rc 2) e some a linha "H=falha" que a base imprimia (rc 1). Segue vermelho; a falha do HEAD deveria continuar listada.

## Sondas
- S1 · classe inexistente, sozinha e com filtro -k · espera: sem veredito com o nome da classe · obtido: rc 2 e "a classe Nao não existe no HEAD nem na base"
- S2 · módulo inteiro que prova mais uma classe inexistente · espera: a prova listada e a rodada sem veredito · obtido: rc 2 com as duas linhas
- S3 · módulo de teste com erro de sintaxe · espera: causa dita, sem veredito · obtido: SyntaxError em tests/test_lib.py nas duas cópias, rc 2
- S4 · SkipTest no topo do módulo · espera: causa dita, sem veredito · obtido: SkipTest nas duas cópias, rc 2
- S5 · SystemExit(0) no topo do módulo · espera: nunca verde · obtido: "executor sem registro em H,B", rc 2
- S6 · erro de arquivo com nome vazio ou em bytes · espera: executor não quebra ao gravar a causa · obtido: FileNotFoundError dito, rc 2
- S7 · teste inexistente em classe existente · espera: mensagem de antes · obtido: "nenhum teste com esse nome no HEAD", rc 2
- S8 · classe criada só com a produção do diff, verde no HEAD · espera: sem veredito, como na base · obtido: rc 2 na base e no HEAD
- S9 · classe criada só com a produção do diff, vermelha no HEAD · espera: falha do HEAD listada · obtido: rc 2 sem a linha da falha (A1)

## Escopo e plano de testes
| Cenário | O que confere | Tipo |
|---|---|---|
| CT-01 | quem muda um script recebe no plano os testes que o citam | caminho feliz e bordas (comentário, docstring, nome parecido, caminho em partes, regra no mapa) |
| CT-02 | o plano da base está contido no plano do head | comparação das duas versões do `planejar` |
| CT-03 | módulo que não carrega | erros (sintaxe, arquivo ausente, SkipTest, SystemExit) |
| CT-04 | classe que não existe | erros e bordas (filtro, mistura com módulo que prova, classe condicional) |
| CT-05 | motivo de nada a rodar | corte do limite, mapa sem arquivo, os dois juntos, arquivo sem leitor |
| CT-06 | regerar os pesos pede o teste do teto | texto da skill e o módulo citado |

Permissões e acessibilidade de tela: `n/a` (ferramenta de linha de comando, sem papel de usuário nem interface). A rodada local foi como root: falha de permissão de arquivo não aparece nela.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 plano recebe quem cita o script | CT-01, `ConvencaoNaoTiraQuemCita` | comentário, nome parecido, regra no mapa | passou |
| CA-2 plano da base contido no do head | CT-02, sonda abaixo | todo arquivo em que a mudança pode agir | passou |
| CA-3 módulo que não carrega | CT-03, `CargaQueFalha`, S3 a S6 | sem arquivo, executor morto | passou |
| CA-4 classe que não existe | CT-04, `ClasseAusente`, S1, S2, S7 a S9 | classe condicional | passou, com A1 |
| CA-5 nada a rodar | CT-05, `MotivoDoNadaARodar` | plano cortado inteiro, dois motivos | passou |
| CA-6 teto ao regerar os pesos | CT-06, `PesosRegerados` | `n/a` | passou |

## Cenários e resultado real
- `python3 -m unittest -q tests.test_testes_diz_a_causa`: 20 testes, OK.
- `python3 -B -m unittest -q tests.test_pesos_teto`: 2 testes, OK.
- CT-02: `planejar` da base e do head, arquivo a arquivo, nos 22 arquivos versionados com teste da convenção e sem regra no mapa, que são os únicos em que a condição nova age. Nenhum módulo perdido, nenhuma troca entre dirigido e completo, 8 arquivos ganharam módulos (entre eles `scripts/arvore-testada.py`, `scripts/pesos-do-ci.py`, `bin/forge_git.py`). O `planejar_afetados` não teve o plano mudado no diff (só o texto da nota). A primeira tentativa, sobre todos os arquivos versionados, estourou o prazo de 590 s sem saída e não conta.
- Leitura do diff: o motivo novo e a causa da carga mudam só a mensagem; a classe ausente segue sem veredito.

## Vermelho antes do verde
`bin/forge-testes --vermelho 33ea0f8cb --modulos test_testes_diz_a_causa`, saída 0 (restrito ao módulo novo do diff):

```
vermelho: base=33ea0f8cb1b0 head=7db2cb1c8345 módulos=test_testes_diz_a_causa (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-diz-a-causa.md, skills/trabalho-em-paralelo/ritmo-e-corte.md
mantidos no HEAD: os dois JSON de tests/mutantes e tests/test_testes_diz_a_causa.py
contagem: não prova (passa na base)=6; prova (API ausente)=2; prova (asserção)=12
```

Os 6 que passam na base guardam o comportamento que não muda (executor morto, classe que existe, módulo que não importa, regra no mapa, sem teste da convenção, arquivo sem leitor).

## Mutação
- Pelo CI no head: os dois jobs `mutação (specs do diff)` (as duas specs `tests/mutantes/v052-testes-diz-a-causa*.json`) passaram, run 53150682877.
- `bin/forge-mutante --cobertura --base 33ea0f8cb`: saída 0, as 14 condições Python mudadas de `bin/forge-testes` listadas como cobertas.

## CI
`gh pr checks 2080` no head `7db2cb1c8`: suíte 3.12 (10 partes), instalação, bateria (passos, 3.14, verificações longas), mutação, catraca e teto de pulados passaram. Pendentes só `bateria (pareceres)`, `bateria (espera parecer)` e `pareceres` (faltam QA e segurança). Os `skipping` são de push na develop e a cobertura informativa.

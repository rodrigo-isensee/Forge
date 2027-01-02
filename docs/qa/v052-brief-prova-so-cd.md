---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-so-cd
commit: 925e06d640953f3f00b32b72b3acc094193e9aea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, o selo recusa a prova que é só cd (PR 2130)

afrouxamento real: não. A mudança só acrescenta uma recusa no selo; nenhum teste, regra ou conferência sai, e a base aceitava tudo o que agora é recusado.

- ci: 925e06d640953f3f00b32b72b3acc094193e9aea verde
<!-- gh pr checks 2130 no head: verdes; pendentes só os status que esperam o parecer e o rótulo -->

## Achados
- A1 (recomendado) bin/forge-check:9773 · há formas de escrever a prova só de pasta que a recusa ainda não cobre; nenhuma é regressão, a base aceitava todas. O detalhe está no relatório do QA à liderança.
- A2 (recomendado) tests/mutantes/v052-brief-prova-so-cd.json:1 · falta o mutante do operando esquerdo do `or` da guarda; a checagem de cobertura dá a linha por coberta e, pela leitura, os testes da prova com crase o derrubariam.

## Sondas
- S1 · prova só com cd, com e sem crase · espera: recusa no selo, pedido intacto · obtido: recusa (a base aceitava e gravava)
- S2 · cd repetido, com e comercial, ponto e vírgula ou barra dupla · espera: recusa · obtido: recusa
- S3 · cd seguido de comando útil na mesma prova · espera: aceita · obtido: aceita e grava
- S4 · comando útil antes do cd · espera: aceita · obtido: aceita
- S5 · comando que só contém ou começa pelas letras cd · espera: aceita · obtido: aceita
- S6 · linha de 10 mil a 80 mil caracteres, 8 formatos, com e sem crase · espera: sem crescimento quadrático · obtido: até 0,17 s, base e head
- S7 · regra nova sobre os briefs gravados (18102 arquivos, 28902 linhas cmd, só leitura) · espera: nenhuma recusa · obtido: 0 recusas

## Plano e critério → teste → resultado
Critérios tirados da etapa E900.2057 (não há especificação de UX). Sondas com brief de mentira em projeto temporário, na base (7bb3371c9) e no head, pelo `brief` e selo reais. Permissões e acessibilidade: não se aplicam (regra de linha de comando, sem tela).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 recusa a prova só cd, com e sem crase | `ProvaSoDeCd.test_a_prova_que_so_troca_de_pasta_reprova_e_ensina`; S1 | cd sem argumento | passou |
| CA-2 recusa vários cd com separadores | mesmo teste; S2 | separador no fim | passou |
| CA-3 aceita cd seguido de comando útil | `ProvaSoDeCd.test_cd_com_comando_e_prova_de_outro_tipo_passam`; S3, S4 | um comando além do cd | passou |
| CA-4 aceita comando que só contém cd | mesmo teste; S5 | prefixo das letras | passou |
| CA-5 recusa no selo não grava; aceite grava | `test_o_selo_recusa_e_nao_grava`, `test_o_selo_aceita_cd_com_comando_e_texto_fora_do_pronto_quando`; S1, S3 | texto fora do Pronto quando | passou |
| CA-6 linha longa | S6 | 80 mil caracteres | passou |

Um caso de borda tem cobertura parcial: ver A1.

## Execução
- `python3 -m unittest -q tests.test_brief_prova_possivel`: 18 testes, OK.
- `bin/forge-testes --vermelho 7bb3371c960df01230d5a6a482fb607c865133f5 --modulos test_brief_prova_possivel`, rc=0:

```
vermelho: base=7bb3371c960d head=925e06d64095 módulos=test_brief_prova_possivel (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-prova-so-cd.md
mantidos no HEAD: tests/mutantes/v052-brief-prova-so-cd.json, tests/test_brief_prova_possivel.py
ProvaSoDeCd.test_a_prova_que_so_troca_de_pasta_reprova_e_ensina · H=ok · B=falha · prova (asserção)
ProvaSoDeCd.test_o_selo_recusa_e_nao_grava · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=16; prova (asserção)=2
```

Os dois testes de aceite do que segue passando não caem na base, como esperado: guardam contra recusa a mais.

## Mutantes (registro do CI, job 165105642489; nada rodado nesta máquina)
`base=7bb3371c960df01230d5a6a482fb607c865133f5 mb=7bb3371c960df01230d5a6a482fb607c865133f5 rev=3f41db9ff857673448096244587db938c4186607` (merge do head na base). Os 5 declarados em `tests/mutantes/v052-brief-prova-so-cd.json` morreram: 3 em `bin/forge-check:9773` e 2 em `bin/forge-check:9711`.

`bin/forge-mutante --cobertura --base 7bb3371c960df01230d5a6a482fb607c865133f5` (estático), rc=0: `bin/forge-check:9773` coberta.

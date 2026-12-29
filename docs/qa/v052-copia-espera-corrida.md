---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-espera-corrida
commit: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052 E900.664, limpeza da espera vencida com clone em curso (PR 1938)

Aprovado. Nos ensaios, a limpeza de uma espera vencida não deixou um clone em curso promover uma cópia pela metade. No código da base o mesmo teste promove o modelo incompleto, e no head não.

afrouxamento real: não. A espera que sai deixa o nome antes de qualquer remoção, sem a troca de nome nada é apagado, e a sobra nunca é conferida nem promovida. A única mudança de alcance é que a pasta `apagando-<nome exato de espera>` passa a ser apagada na rodada, sem esperar o prazo; nome parecido continua ficando.

- ci: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5 verde

`gh pr checks 1938`: suíte 1/10 a 10/10, `mutação (specs do diff)` de `tests/mutantes/v052-copia-espera-corrida.json`, instalação e catraca com `pass`; só o `bateria`, que espera o parecer, está pendente. A mutação não rodou à mão (brief), e a saída dela não está colada: o registro do job fica no CI. `bin/forge-mutante --cobertura --base 5f4e31805a97`: as quatro linhas de guarda mudadas em `bin/forge-copia` saem `coberta`.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 limpeza no meio da cópia não promove modelo incompleto | CT-01, CT-02 | clone parado na metade; registro gravado depois da troca de nome | passou |
| CA-2 falha no meio da remoção deixa a sobra fora do nome | CT-03, CT-04, CT-05 | processo morto na remoção e logo após a troca de nome; troca de nome negada | passou |
| CA-3 a rodada seguinte recolhe a sobra | CT-03, CT-06, CT-07 | pasta, arquivo, link, FIFO; nome parecido | passou |
| CA-4 o modo que só diz não apaga nada | CT-03, CT-05 | árvore igual antes e depois | passou |
| CA-5 nenhuma cópia em uso é apagada | leitura do diff, CT-07 | link para fora dentro da sobra e no lugar dela | passou |
| CA-6 o tamanho da cópia pronta não muda | leitura do diff, CT-08 | manifesto do modelo promovido | passou |

## Plano
Correção sem especificação nova: os critérios vêm do brief. Tudo em repositório e pasta temporários. Permissões: `n/a` além da troca de nome negada; acessibilidade: `n/a` (linha de comando).

## Cenários e resultado real
| Cenário | Origem | O que foi feito | Resultado |
|---|---|---|---|
| CT-01 | autor | cópia parada na metade, espera vencida, limpeza, o clone termina durante a remoção; segunda rodada | nada promovido; a sobra sai |
| CT-02 | autor | `registro.json` gravado depois da troca de nome | fica só na sobra; não promove |
| CT-03 | autor | processo morto dentro da remoção; rodada que só diz; rodada que apaga | árvore igual na primeira; a segunda apaga a sobra e a vista |
| CT-04 | autor | troca de nome negada | a espera fica inteira |
| CT-05 | QA | processo morto logo após a troca de nome e `registro.json` bom devolvido à sobra | rodada que só diz não muda nada; a que apaga não promove |
| CT-06 | autor | nome quase igual ao da sobra | fica |
| CT-07 | QA | sobra que é link, arquivo, FIFO e pasta com links para fora | as quatro saem; o alvo dos links fica intacto |
| CT-08 | QA | espera boa ao lado de uma sobra da mesma chave | promove com o mesmo manifesto; a sobra sai |

CA-5 e CA-6 por leitura: o diff só muda o que `deps --selar` faz dentro de `deps-espera`. A criação da cópia, a união, o `varrer` e o `limpar` não mudaram, e o modelo pela metade em `deps` continua apagado no próprio nome (o padrão de nome não bate).

## Execução
- Head, `python3 -m unittest` das classes `CloneEmCurso`, `LimpaEspera` e `EsperaVencida` de `tests.test_forge_copia_deps`: `Ran 31 tests in 43.790s`, `OK` (carga 26.02 no início). O brief cita `tests/test_forge_copia.py`, mas os testes do item estão no módulo `_deps`.
- Roteiro do QA (fora do repositório), CT-05, CT-07 e CT-08, no head: `Ran 3 tests in 4.393s`, `OK`.

Vermelho antes do verde, à mão (numa cópia temporária com o `bin/forge-copia` de 5f4e31805a97 e os testes do head; o `forge-testes --vermelho` roda o módulo inteiro e ficou fora, pela ordem de rodar só as classes):

```
FAIL: test_apagar_com_o_clone_em_curso_nunca_promove_modelo_incompleto
    self.assertNotIn("promovida", segunda.stdout)
FAIL: test_registro_gravado_depois_do_rename_fica_so_na_sobra
FAIL: test_rodada_morta_no_meio_deixa_a_sobra_fora_do_nome_e_a_seguinte_a_recolhe
FAIL: test_sem_o_rename_a_espera_fica_inteira
Ran 5 tests in 6.215s
FAILED (failures=4)
```

O quinto teste (nome exato) passa na base porque guarda o que já valia. Os três cenários do roteiro também falham na base (`Ran 3 tests`, `failures=3`).

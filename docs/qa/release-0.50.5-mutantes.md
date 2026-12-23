---
tipo: qa
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-mutantes
commit: 86350dfc397c3246f356402abe9436b1eb6c2a86
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: release-0.50.5, mutantes das três guardas (E2.18, PR 1672)

- ci: 86350dfc397c3246f356402abe9436b1eb6c2a86 verde

Há afrouxamento real: **não**. O diff contra `317ddbba316c1e05d82dcbb6df52d92a2773501f` tem 48 linhas só de acréscimo, em `tests/mutantes/release-0.50.5-mutantes.json` e `tests/test_forge_copia_deps.py`: nenhum código de produção, teste existente, configuração ou invariante muda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R-QA, `bin/forge-check:2925`: a prova do doutor sozinha faz do projeto um candidato | `test_vd3_sem_marca.Abuso.test_p10_clone_sem_o_marcador_do_projeto` | clone sem o marcador do projeto | passa sem o mutante; cai com ele |
| R-QA, `bin/forge-copia:689`: sem chave a cópia não vai à espera | `test_forge_copia_deps.Modelo.test_sem_chave_nao_vai_a_espera_mesmo_ligada` (novo) | versão ilegível, com a criação automática religada | passa sem o mutante; cai com ele |
| R-QA, `bin/forge-copia:939`: o modo seco só abre o que já existe | `test_forge_copia_deps.Selar.test_espera_integra_promoveria_sem_escrever_nada` | estado ainda sem a pasta de destino | passa sem o mutante; cai com ele |

## Cenários e resultado real

Cada mutante foi aplicado à mão na cópia do QA, rodando só o teste citado, e desfeito em seguida (`git status --short` vazio depois). Cada trecho ocorre uma vez no arquivo, na linha acusada.

- `bin/forge-check:2925`: sem o mutante `OK`; com ele `AssertionError: Tuples differ: ('ok', None) != ('atrasada', 'bloqueio')`. Motivo certo: o bloqueio some quando a prova do doutor deixa de contar.
- `bin/forge-copia:689`: sem o mutante `OK`; com ele `AssertionError: 1 != 0` no subteste `versao=['false']`. Motivo certo: a cópia sem chave foi à espera. O teste novo cobre os dois lados, com chave (versão válida, 1 ida) e sem chave (versão ilegível, 0 idas).
- `bin/forge-copia:939`: sem o mutante `OK`; com ele o modo seco tenta criar o destino e sai `recusaria ... não abre sem seguir link ([Errno 2] No such file or directory)`, `(1, ...) != (0, 'promoveria ...')`. A queda vem do ramo trocado; ela ocorre na conferência da saída, antes da comparação da árvore.

Mutação no CI (job `mutação (specs do diff)`, run 51322548151, job 158549295873): `base=317ddbba316c1e05d82dcbb6df52d92a2773501f`, pedido `release-0.50.5-mutantes`, os três `morreu` (`bin/forge-check:2925`, `bin/forge-copia:689`, `bin/forge-copia:939`).

Cobertura contra a homolog (`bin/forge-mutante --cobertura --base origin/homolog`, `base=4b1e91fdb697d0704890215afdb0e6652ef25166`, `rev=86350dfc397c3246f356402abe9436b1eb6c2a86`): as três linhas saem `coberta`; nenhuma linha `sem mutante`, `apagada` ou `só equivalente`. O comando sai `rc=1` por duas linhas `isenta velha` de `tests/mutantes/v049-vd3-sem-marca-3.json`, spec que este PR não toca; `rc=1`, portanto, não é cobertura completa sem ressalva. O veredito da catraca da promoção é o do PR dela, não este.

Vermelho antes do verde: o teste novo fixa comportamento que já existe no código de produção, sem mudança a reverter na base; o vermelho é o do mutante em `bin/forge-copia:689`, acima.

CI do head (`gh pr checks 1672`): todos os checks concluídos em `pass`, fora os `skipping` de push na develop e de cobertura informativa. A suíte não foi rodada à mão. Acessibilidade e E2E: `n/a` (sem tela).

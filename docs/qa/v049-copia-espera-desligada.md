---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera-desligada
commit: 12034d82aaf6fe841063ec844dec9c3ae01fcb37
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049-copia-espera-desligada (PR 1665, E1.3414)

Aprovado, sem achado de QA. A instalação da cópia não cria mais `deps-espera` e, com modelo, segue usando o modelo. As specs de mutante `-2`, `-3` e `-4` não rodaram nesta etapa (ver "Mutantes").

- ci: 12034d82aaf6fe841063ec844dec9c3ae01fcb37 verde

Lido dos check-runs do próprio sha (run 51159024816 e a catraca): nenhum vermelho; só os jobs de push na develop e o de cobertura aparecem pulados. A suíte rodou nas 10 partes.

## Plano e resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com lockfile e sem modelo, não nasce `deps-espera` | `test_instalar_nao_cria_espera` | duas cópias seguidas | passou |
| A cópia funciona como na 0.50.4 | comparação com o `bin/forge-copia` da tag v0.50.4 | rc, pasta de dependências, pasta das cópias | passou |
| Com modelo, segue usando o modelo | `test_clona_o_modelo_conferido_com_reflink_obrigatorio`, `test_promove_e_a_copia_nova_usa_o_modelo` | modelo posto à mão e modelo promovido pelo `deps --selar` | passou |
| Modelo alterado ou sem âncora não é usado | classe `Modelo` | integridade do modelo | passou |
| As guardas da espera e do `deps --selar` não mudam | classes `Modelo`, `Selar` e `Promover` | link, esquema, disco, falha do clone | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_copia_deps`: 100 testes, OK (76 s).
- Comparação com a 0.50.4, por script descartável sobre a stack falsa do teste, duas cópias em cada versão: rc 0 nas quatro, `dm` só com a instalação própria, pasta das cópias só com `origem` e `wt`, nenhum clone de blocos. O head mantém o aviso de que não há modelo da chave, que a 0.50.4 não tem.
- Limite: o clone de blocos dos testes com modelo usa um `cp` falso; o reflink real não foi exercitado aqui.

## Vermelho antes do verde
```
vermelho: base=fdfd46634988 head=a8d0a39ddb48 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-espera-desligada.md, changelog.d/v049-copia-espera.md, docs/reviews/v049-copia-espera-desligada.md, docs/security/v049-copia-espera-desligada.md
mantidos no HEAD: tests/mutantes/v049-copia-espera-desligada.json, tests/mutantes/v049-copia-espera.json, tests/test_forge_copia_deps.py
tests.test_forge_copia_deps.Modelo.test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_deps.Modelo.test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_deps.Modelo.test_instalar_nao_cria_espera · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_deps.Modelo.test_registro_fora_do_esquema_nao_cria_espera · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=96; prova (asserção)=4
```
O head da rodada, `a8d0a39dd`, só soma ao sha revisado os pareceres de review e de segurança.

## Mutantes
- `tests/mutantes/v049-copia-espera-2.json`, `-3.json` e `-4.json`: **não rodaram aqui**. O `forge-mutante` recusou pelo teto de carga (load1/nproc 1.00 no teto 0.75; nada foi executado) e a carga seguiu alta na espera (load de 18 a 29 em 4 núcleos). Como o brief manda, vale a rodada do parecer de segurança no mesmo sha: 29 de 29 mortos nas cinco specs (`docs/security/v049-copia-espera-desligada.md`), aplicados um a um numa cópia descartável.
- `tests/mutantes/v049-copia-espera-desligada.json` e `v049-copia-espera.json`: mortos no CI do sha revisado (jobs `mutação (specs do diff)` verdes).
- Cobertura do diff: as duas linhas de guarda mudadas (a constante e a condição em `bin/forge-copia:689`) têm cada uma o seu mutante declarado; `forge-mutante --cobertura` marca a condição como coberta.

## Observações
- A ligação entre a falha da espera e o rc do `--instalar` deixou de ser testada; já está no achado do review (`docs/reviews/v049-copia-espera-desligada.md`), sem achado repetido aqui.
- As esperas já criadas por versões da `develop` continuam no disco, como o PR declara.
- Permissões e acessibilidade: não se aplicam (linha de comando, sem interface).

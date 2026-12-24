---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-area-git-neutro
commit: 02330890ec3bc22d93389477c0842bf85d7abba9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-24
---
# QA: v049 (E1.3856), salvamento da área de controle (PR 1729)

**afrouxamento real: não.** O salvamento passa a recusar casos que antes aceitava; o diff não tira conferência, teste nem limite (os casos de segredo e de arquivo grande respondem igual na base e no head).

- ci: 02330890ec3bc22d93389477c0842bf85d7abba9 verde

## Achados
- A1 (recomendado) bin/forge-check:7448 · o aviso de config não diz qual chave sobra: manda comparar a lista da área com PERMITIDAS, num arquivo do plugin. Vale para chaves comuns que a base salvava (autocrlf, quotepath, push.default, pull.rebase, pushurl). Nomear a chave no aviso.
- A2 (recomendado) bin/forge-check:7445 · os comandos do aviso saem sem aspas: com espaço no caminho da área, o comando copiado falha (rc 128, "cannot change to"). Reproduzido.
- A3 (recomendado) bin/forge-check:7451 · repositório preparado à mão e não commitado: só mover a pasta, como o aviso manda nesse caso, repete a recusa; `rm --cached` resolve. O aviso o condiciona a "já foi commitado". Reproduzido.

## Critério → teste → resultado
| Critério (E1.3711 e perguntas do brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ganchos da área não rodam e ela é salva | `test_ganchos_da_area_nao_rodam_e_ela_e_salva` | pasta padrão e pasta própria | passou |
| Config fora da lista recusa, sem envio | `test_add_com_filtro_na_config_recusa_e_diz_como_corrigir`; sondas de config | chave a chave | passou |
| Repositório aninhado recusa e sai do preparado | `test_aninhado_novo_...`, `test_aninhado_ja_no_indice_...` | antes e depois do `add` | passou |
| Leitura que falha recusa | `test_config_ilegivel_recusa` | pasta sem git | passou |
| Área comum grava o mesmo que antes | `test_area_comum_grava_...`; base × head | sem commit, com commit, sem mudança | passou |
| Arquivo solto | base × head | solto na raiz, em `docs/` e repositório fora das pastas salvas | igual à base |
| Nome acentuado | base × head | arquivo e pasta com acento e espaço | igual à base |
| A recusa diz o que fazer | seguir o aviso e salvar de novo | chave, include, aninhado novo e commitado | passou, com A1 a A3 |

## Cenários e resultado real
Base 45234fbe contra o head, em áreas, remoto e pasta pessoal descartáveis, Linux, git 2.53.

**Os comandos respondem como na base?** Na área comum, sim: mesma linha, mesmo código de saída, mesmos arquivos no remoto e mesmo estado local. Igual também: área sem commit, área com commit e sem mudança, arquivo solto, nome acentuado, segredo preparado e repositório aninhado sem commit próprio. Área vazia, sem o documento do pedido: rc 1 nas duas.

**Onde muda, por desenho:**
- chave fora da lista na config local, que a base salvava e o head recusa: `pushurl` igual ao `url`, `core.autocrlf`, `core.quotepath`, `credential.helper`, `remote.origin.gh-resolved`, `push.default`, `pull.rebase`, `branch.<nome>.rebase`, `commit.gpgsign` e `include.path`;
- repositório aninhado com commit: a base já recusava; o aviso agora diz o conserto.

Em todas as recusas novas, nada vai ao remoto, nada fica preparado e o registro sai com rc 0.

**A recusa diz o que fazer?** Sim no caso comum: listar as chaves, tirar com `--unset-all` e registrar de novo salvou (chave comum e `include.path`). Mover o repositório novo, ou `rm --cached` no commitado, também salvou. Ressalvas em A1 a A3.

A área de controle em uso nesta máquina passa na conferência nova (só leitura).

**Testes do diff:** `python3 -m unittest tests.test_area_git_neutro tests.test_conferencia_registrar`: 23 testes, OK.

**Vermelho antes do verde:**
```
vermelho: base=45234fbe7c14 head=d552a292f0ca módulos=test_area_git_neutro (restrito por --modulos)
test_add_com_filtro_na_config_recusa_e_diz_como_corrigir · H=ok · B=falha · prova (asserção)
test_aninhado_ja_no_indice_recusa_antes_do_add · H=ok · B=falha · prova (asserção)
test_aninhado_novo_recusa_no_indice_e_o_tira_dele · H=ok · B=falha · prova (asserção)
test_area_comum_grava_com_os_atributos_e_o_autor_da_pasta_pessoal · H=ok · B=ok · não prova (passa na base)
test_config_ilegivel_recusa · H=ok · B=erro · prova (API ausente)
test_ganchos_da_area_nao_rodam_e_ela_e_salva · H=ok · B=falha · prova (asserção)
```
O que passa na base é a guarda de não regressão da área comum. O head do comando (d552a292) só soma ao `commit:` os pareceres de review e de segurança.

**Mutação:** não rodei à mão. O check `mutação (specs do diff)` do CI passou: os 7 mutantes de `tests/mutantes/v049-area-git-neutro.json` morreram (opções neutras, lista da config, repositório aninhado, leitura que falha, conferência antes e depois do `add`, desfazer o preparado). `bin/forge-mutante --cobertura --base 45234fbe` deu rc 0, sem linha de guarda descoberta, e a lista confere com o diff.

**CI:** check-runs do `commit:` concluídos e verdes; pendentes no PR só o que espera parecer e rótulo.

**Não verificado:** suíte completa à mão (fica no CI), outra versão do git e outro sistema.

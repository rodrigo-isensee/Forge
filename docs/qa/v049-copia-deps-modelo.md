---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 331c11b0e388e65dd52257a7969170f750704c67
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2397, PR 1535, corte C6a do COPIA-LEVE-DISCO)

Reprovado sobre o `commit:` acima por um mutante meu que sobrevive (A1). O resto do C6a está provado: os 21 testes cobrem uma linha da tabela de ataques cada, caem na base e passam no head, e os 34 mutantes declarados morrem no CI.

- ci: 331c11b0e388e65dd52257a7969170f750704c67 verde

`gh pr checks 1535` no head: suíte 1 a 10 (3.12), instalação 3.14, teto de pulados, `mutação (lista das specs)` e as oito specs do diff (`v049-copia-deps-modelo`, `-2` a `-5`, `v0476-stack-deps-2`, `v0479-copias-pasta-propria`, `v049-copia-instalar-subpasta-2`) em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.

## Achados
- A1 (bloqueante) bin/forge-copia:380 · mutante meu sobrevive: trocar o modo do arquivo por 0 no `manifesto` deixa os 21 testes verdes. Falta o caso chmod (+x) no modelo depois da âncora no teste de modelo alterado, com mutante da linha.
- A2 (recomendado) bin/forge-copia:437 · um `.novo` real (não link) deixado por um forge-copia morto no meio do clone não é apagado na próxima vez; o desenho diz "sobra e é apagado". Só o `cp` morto está testado.

## Critério → teste → resultado
Obrigações: as linhas C6a de "Ataques" do desenho (`docs/arquitetura/copia-leve-disco.md`). Testes em `tests/test_forge_copia_deps.py` (classe `Modelo`).

| Ataque (C6a) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| outra montagem ou sem reflink | `test_sem_reflink_instala_a_propria`, `test_modelo_noutra_montagem_nem_tenta_o_clone`, `test_clona_o_modelo_conferido_com_reflink_obrigatorio` | `--reflink=always` no argv; `st_dev` diferente não chama o `cp` | passou; vermelho na base |
| modelo alterado depois da âncora | `test_modelo_alterado_depois_da_ancora_instala_a_propria` | mesmo tamanho e mtime, arquivo a mais, fifo, link para `/etc/passwd`; modo (A1) | passou; lacuna no modo |
| `pacotes/<x>` mudou e o lockfile não | `test_pacote_local_mudado_sem_mudar_o_lockfile_muda_a_chave`, `test_dependencia_local_do_json_entra_na_chave`, `test_argv_do_instalar_entra_na_chave` | chave por id de árvore, texto e JSON | passou; vermelho na base |
| dependência local fora da cópia | `test_dependencia_local_fora_da_copia_recusa_a_chave`, `test_dependencia_local_fora_do_git_recusa_a_chave` | `..`, link, não versionada | passou; vermelho na base |
| modelo, `deps/`, `.novo`, âncora, config como link | `test_link_no_modelo_ou_no_novo_nao_e_seguido`, `test_novo_ja_na_copia_nao_e_seguido`, `test_novo_trocado_por_link_durante_o_clone_e_recusado`, `test_ancora_como_link_nao_e_lida`, `test_config_da_chave_como_link_nao_e_lida` | link no modelo, na chave, em `deps/`, `.novo` pré-existente e trocado durante o clone | passou; vermelho na base |
| interrupção no meio do clone | `test_interrupcao_no_meio_do_clone_nao_deixa_metade` | `cp` morto com `kill -9`; sem `node_modules` pela metade; forge-copia morto não testado (A2) | passou |
| `node_modules` no git da cópia | `test_pasta_de_dependencias_fica_fora_do_git_da_copia`, `test_pasta_de_dependencias_ja_versionada_instala_a_propria` | `git add -A` e status vazio; pasta já versionada não é misturada | passou; vermelho na base |
| modelo ou âncora ausente; `modelo` inválido; runtime ausente | `test_modelo_sem_ancora_nao_e_usado`, `test_ancora_sem_modelo_nao_e_usada`, `test_modelo_invalido_no_instalar_json_e_recusado`, `test_runtime_ausente_ou_versao_ilegivel_instala_a_propria` | seis formas de `modelo` inválido; versão vazia, rc 3, ausente | passou; vermelho na base |

Ambiente (AR-4): stack e `cp` falsos no PATH, `XDG_STATE_HOME` temporário, sem `GH_TOKEN`. Nenhum teste pulado; módulo rodou 21 testes.

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 92464bcc7ec25e04f12fa0f110f086f86787ab8d --modulos test_forge_copia_deps` (rc=0).
```
vermelho: base=92464bcc7ec2 head=331c11b0e388 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, bin/forge-testes, changelog.d/v049-copia-deps-modelo.md, docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md, stacks/node-react/instalar.json, stacks/node-react/pronto.md
contagem: prova (API ausente)=16; prova (asserção)=5
```
Nenhum dos 21 passa na base.

## Mutação
- Os 34 mutantes novos (M1 a M35, em cinco specs; 7+8+8+8+3 declarados, nenhum equivalente) e as três specs antigas realinhadas: provados pelos jobs `mutação (specs do diff)` do CI no head, todos `pass` (carga alta na máquina; instrução do brief). Não os rerrodei.
- `bin/forge-mutante --cobertura --base 92464bcc7ec25e04f12fa0f110f086f86787ab8d`: 24 linhas `coberta`, nenhuma `sem mutante`; as três `spec editada` são as realinhadas.
- Sonda minha, à mão, na cópia (restaurada depois): `bin/forge-copia:380` com `stat.S_IMODE(s.st_mode)` trocado por `0`. `python3 -m unittest tests.test_forge_copia_deps`: `Ran 21 tests ... OK`. Sobrevive: A1.

## Janela de carga
Sem `cpu.pressure` no cgroup (PSI desligado). `cpu.stat` na leitura final: `usage_usec 297439893864`, `throttled_usec 40606016422`. O módulo (8 s) e o vermelho (14 s) são curtos e não dependem de tempo; a mutação vale pelo CI.

---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 992cbf0612a1b67656537a8b37bfd922a6d56ca2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2422, PR 1535, revalidação do corte C6a)

Aprovado sobre o `commit:` acima. A volta E1.2412 fecha os dois achados do meu parecer anterior (E1.2397, `331c11b0`): A1 (modo do arquivo no modelo) e A2 (`.novo` de forge-copia morto). Reteste só o delta de `forge-check parecer delta docs/reviews/v049-copia-deps-modelo.md` (`331c11b0..992cbf06`).

- ci: 992cbf0612a1b67656537a8b37bfd922a6d56ca2 verde

`gh pr checks 1535` no head: suíte 1 a 10 (3.12), instalação 3.14, teto de pulados, `mutação (lista das specs)`, as dez specs do diff (inclui `-6` e `-7`), `catraca` e `catraca (conferência)` em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.

## Fechamento dos achados anteriores
| Achado | Teste / mutante | Resultado |
|---|---|---|
| A1 (modo no manifesto) | `test_modelo_alterado_depois_da_ancora_instala_a_propria` (5.º caso: `chmod 0o755`, mesmo tamanho e mtime) · M36 | fechado. Sonda minha, à mão: `S_IMODE` trocado por `0` em `bin/forge-copia`: `Ran 24 tests ... FAILED (failures=1)`; cópia restaurada. M36 `pass` no CI |
| A2 (`.novo` real de forge-copia morto) | `test_novo_que_sobrou_de_um_forge_copia_morto_e_apagado` · M41, M42, M43 | fechado: o `.novo` fora do git sai e o modelo entra; o `.novo` que é link fica e o alvo não é apagado; o versionado fica e a cópia instala a própria. M41 a M43 `pass` no CI |

## Delta testado (M36 a M48)
| Mudança no delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `config` com `.` ou `..` recusado (`modelo_valido`) | `test_modelo_invalido_no_instalar_json_e_recusado` (caso `[".."]`) · M37 | nome de config fora da pasta | passou; vermelho na base da volta |
| `link:` do `importers:` do pnpm relativo ao importador; `file:` e fora do bloco, ao lockfile | `test_link_do_importador_do_pnpm_e_relativo_a_pasta_dele` (4 formas) · M38 a M40, M46 a M48 | `nucleo` na raiz não substitui `pacotes/nucleo` | passou; vermelho na base da volta |
| sha256 em blocos de 1 MiB (`resumo`) | `test_arquivo_maior_que_um_bloco_alterado_no_fim_instala_a_propria` | alteração depois do 1.º bloco | passou; sem mutante declarado: sonda minha lendo só o 1.º bloco falha o módulo (1 falha) |
| `sem_sobra` no `do_modelo` | teste do A2 acima; `test_novo_ja_na_copia_nao_e_seguido`, `test_pasta_de_dependencias_ja_versionada_instala_a_propria` (M30, M31, realinhados) | `.novo` link, versionado, de sobra | passou |
| `.forge/deps/` e `.forge/wt/` nos ignorados do `forge-init` | `tests.test_forge.ForgeInit.test_modelos_de_dependencias_e_copias_ficam_fora_do_git` · M44, M45 | o modelo não entra no git do projeto | `pass` no CI (teste na suíte, parte verde) |

Ambiente (AR-4): stack e `cp` falsos no PATH, `XDG_STATE_HOME` temporário. Nenhum teste pulado; o módulo rodou 24 testes, `OK` (11 s).

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 331c11b0e388e65dd52257a7969170f750704c67 --modulos test_forge_copia_deps` (rc=0).
```
vermelho: base=331c11b0e388 head=992cbf0612a1 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, bin/forge-init, changelog.d/v049-copia-deps-modelo.md, docs/qa/v049-copia-deps-modelo.md, docs/reviews/v049-copia-deps-modelo.md, docs/security/v049-copia-deps-modelo.md
contagem: não prova (passa na base)=21; prova (API ausente)=1; prova (asserção)=2
```
Provam: `test_link_do_importador_do_pnpm_e_relativo_a_pasta_dele`, `test_modelo_invalido_no_instalar_json_e_recusado`, `test_novo_que_sobrou_de_um_forge_copia_morto_e_apagado`. Os outros 21 passam na base da volta por serem testes da primeira rodada. Dois deles são reforços do delta que passam na base de propósito: o caso `chmod` (A1: o código já gravava o modo, faltava o teste; provado pelo M36) e o arquivo maior que um bloco (A4 do review; provado pela sonda do 1.º bloco).

## Mutação
- Os mutantes M36 a M48 (specs `-6` e `-7`, e os M5, M30 e M31 realinhados nas specs `-4` e original): provados pelos jobs `mutação (specs do diff)` do CI no head, todos `pass`, carga alta na máquina (instrução do brief). Não os rerrodei.
- `bin/forge-mutante --cobertura --base 331c11b0e388e65dd52257a7969170f750704c67`: `base=331c11b0e388e65dd52257a7969170f750704c67 mb=331c11b0e388e65dd52257a7969170f750704c67 rev=992cbf0612a1b67656537a8b37bfd922a6d56ca2`; 10 linhas `coberta`, nenhuma `sem mutante`; as duas `spec editada` são as realinhadas.
- Sondas minhas, à mão, na cópia (restaurada, `git status` limpo): modo trocado por `0` e leitura só do 1.º bloco; as duas derrubam o módulo.

## Janela de carga
Sem `cpu.pressure` no cgroup (PSI desligado). `cpu.stat`, leitura do início: `usage_usec 307610674357`, `throttled_usec` ~40,9 bilhões; fim: `usage_usec 307732724857`, `throttled_usec 40946134642`. O módulo (11 s) e o vermelho (27 s) são curtos e não dependem de tempo; a mutação vale pelo CI.

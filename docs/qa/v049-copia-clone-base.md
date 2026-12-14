---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 6db05c5ac863b36b36c4eb5dccb9c34d7dc17982
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (COPIA-CLONE-BASE, corte C2 do COPIA-LEVE-DISCO, PR 1488)

Head 06413348, base 77b03e77 (develop com o C1). O diff é de 39 linhas em `bin/forge-copia` (a função `base_conferida`, o `--reference-if-able` no clone, a base primeiro na sombra do `varrer`), a classe `Clone` em `tests/test_forge_copia_base.py` (12 testes), a spec `tests/mutantes/v049-copia-leve-6.json` (7 mutantes) e o realinhamento das linhas de quatro specs antigas. As obrigações são as 7 linhas "C2" da tabela "Ataques antes do código" de `docs/arquitetura/copia-leve-disco.md`.

- ci: 6db05c5ac863b36b36c4eb5dccb9c34d7dc17982 verde

Comentário: `gh pr checks 1488` no head 6db05c5a (run 49389423469, headSha conferido): as 10 partes da suíte, instalação, árvore já provada, teto de pulados, verificações longas, as 6 specs de mutação do diff, `catraca (conferência)` e `catraca` verdes; fica só a bateria que espera os pareceres. `git ls-remote origin` dá o mesmo head. Revalidação da volta 1 (E1.2196), delta 06413348..6db05c5a: seção ao fim.

## Critério → teste → resultado
| Critério (linha C2 da tabela de ataques) | Teste (`tests.test_forge_copia_base.Clone`) | Fronteira protegida | Resultado |
|---|---|---|---|
| base ausente: clone de hoje e aviso | `test_sem_base_clona_como_hoje_e_avisa` | base inexistente | passou |
| base ilegível (arquivo no lugar): clone de hoje e aviso | `test_base_ilegivel_clona_como_hoje_e_avisa` | base que não se lê | passou |
| base corrompida (pacote truncado): o git busca no origin o que falta | `test_base_corrompida_o_clone_traz_o_que_falta_do_origin` | pacote cortado em 100 bytes | passou |
| alternates no `limpar` e no `varrer`: commit só da base conta; alternates reescrito não muda o veredito | `test_limpar_e_a_sombra_do_varrer_contam_o_commit_que_so_a_base_tem` | alternates apontando para o nada, URL com `.git` | passou |
| `gc --prune=now` numa cópia: a base e a outra cópia seguem íntegras | `test_gc_numa_copia_nao_tira_objeto_da_base_nem_da_outra_copia` | `count-objects` da base igual, `fsck --full` da outra cópia | passou |
| commit novo na cópia: fica no `.git` dela, base inalterada | `test_commit_novo_na_copia_fica_nela_e_a_base_nao_muda` | objeto ausente na base | passou |
| a referência é só a base de `estado()` (principal, outra cópia ou argumento não valem) | `test_a_referencia_e_so_a_base_de_estado_nunca_o_principal_outra_copia_ou_argumento` | 3 origens (principal, URL, `--base`) | passou |
| base sem `forge.conferida` com objeto falso: não é referência | `test_base_sem_a_marca_e_com_objeto_falso_nao_e_referencia` | marca removida e blob forjado | passou |
| base que é link, ou `objetos/` que é link: não é referência | `test_base_que_e_link_nao_e_referencia`, `test_objetos_que_e_link_nao_e_referencia` | os dois níveis de link | passou |
| origin fora da lista positiva não usa base, mesmo com a marca | `test_origin_fora_da_lista_positiva_nao_usa_base_mesmo_com_a_marca` | `file://` com base copiada e marcada | passou |
| caminho feliz: a cópia lê os objetos da base, sem pacote próprio | `test_com_a_base_conferida_a_copia_le_os_objetos_dela` | `alternates` único, zero `.pack` | passou |

## Cenários e resultado real
- **Vermelho antes do verde** (`R-QA`): `bin/forge-testes --vermelho 77b03e773b6408b4971a4cfb143001afd79997f8 --modulos test_forge_copia_base`, rc 0, saída: `vermelho: base=77b03e773b64 head=06413348c548 módulos=test_forge_copia_base (restrito por --modulos)`; revertidos à base `bin/forge-copia` e o changelog; contagem `não prova (passa na base)=22; prova (asserção)=12`. Os 12 que provam são os 12 da classe `Clone`, todos `H=ok · B=falha`; os 22 que passam na base são os de C1 e o controle.
- **Cobertura da lista de mutantes contra o diff** (`bin/forge-mutante --cobertura --base 77b03e77`): toda condição Python mudada tem mutante declarado: `bin/forge-copia:672`, `:844`, `:847` (dois mutantes, um por lado do `or`), `:851`, `:967` e `:969`. Sem linha de guarda descoberta.
- **Mutantes** (`bin/forge-mutante tests/mutantes/v049-copia-leve-6.json tests/mutantes/v049-copia-leve-1.json tests/mutantes/v049-gc-auto-no-commit.json --processos 2`, rc 0): os 7 do C2 morreram (`:844`, `:847` duas vezes, `:851`, `:967`, `:969`, `:672`), os 8 do C1 e o do `gc-auto` também. As duas specs que o diff só realinhou (`v048-forge-copia-origem-2`, 8 mortos, rc 0; `v0481-copia-base`, 7 mortos, rc 0) seguem sem sobrevivente. Uma só morte por erro, no C1 (`bin/forge-copia:820`, o teste declarado dá erro sob o mutante e passa sem ele), aceita pela ferramenta e sem ligação com o diff. A 1.ª tentativa da spec `v048-forge-copia-origem-2` saiu rc 2 por carga acima do teto; repetida com folga, rc 0.
- **Janela de carga** (cgroup, `cpu.pressure` não existe; `cpu.stat`): `forge-mutante` leu `load1/nproc 0.00 (teto 0.75)` e 13,0 GB livres no início da rodada e 12,9 GB na última; `usage_usec` do cgroup 84701756106 no início. A rodada de mutantes só segue com folga lida pela ferramenta, então não é inconclusiva.
- **Fora da tabela, sondado** (não vira teste novo, a tabela já decide): a base lida só por `estado()` e a URL; o argumento `--origem` e o caminho do principal nunca entram no `--reference-if-able` (o teste da referência olha as chamadas do git nos três modos). O C2 não reconfere o hash a cada leitura, como o desenho declara; o fechamento é o `fsck` do C1 e a marca.
- **Suíte inteira:** não rodada à mão (PARECER-LE-O-CI); vale o run do head citado acima.
- **Acessibilidade e E2E de navegador:** n/a, o diff é só de linha de comando.

## Bugs
Nenhum bug aberto. Pedido de correção do review ou da segurança sobre o código de produção volta ao `tech-lead`, autor do PR.

## Revalidação (volta 1, E1.2196): delta 06413348..6db05c5a
O delta: `cruza_o_sandbox` passa a ser uma conta só (escrita da base do C1 e leitura no clone); `base_conferida(url, *topos)` recusa a pasta de estado que o sandbox escreve (S1) e a base com `alternates` ou `objects/` como atalho (S2); o `main` confere o settings da raiz do repositório e o da `--origem` local; o clone passa a `--no-checkout` (o A1 do parecer anterior, resolvido); a sombra do `varrer` passa o repositório da cópia. Nenhum achado novo.

| Critério da volta | Teste (`tests.test_forge_copia_base.Clone`) | Fronteira protegida | Resultado |
|---|---|---|---|
| S1: allowWrite cobrindo a pasta de estado, em 4 settings, não vale no clone | `test_pasta_de_estado_que_o_sandbox_escreve_nao_vale_no_clone_em_todo_settings` | os 4 settings; blob trocado na base | passou |
| S1: settings da `--origem` local, clone rodado de fora | `test_allow_write_da_origem_local_vale_no_clone_rodado_de_fora_dela` | cwd fora de repositório | passou |
| S1: clone rodado de subpasta usa a raiz | `test_allow_write_do_repositorio_vale_no_clone_rodado_de_uma_subpasta` | subpasta | passou |
| S2: base com `alternates` ou `objects/` atalho não é referência | `test_base_com_alternates_ou_objects_como_link_nao_e_referencia` | os dois casos, blob falso fora da base | passou |
| clone sem checkout: só o switch grava a árvore | `test_o_clone_nao_grava_a_arvore_da_branch_padrao_antes_do_switch` | só `.git` após o clone; branch nova, padrão e `--d2` | passou |

- **Vermelho antes do verde** (`R-QA`): `bin/forge-testes --vermelho 06413348c548e44523ec8342c9c57537a817888f --modulos test_forge_copia_base`, rc 0; contagem `não prova (passa na base)=34; prova (asserção)=5`. Os 5 que provam são os da tabela, todos `H=ok · B=falha`.
- **Cobertura** (`bin/forge-mutante --cobertura --base 06413348`): as condições mudadas (`:823`, `:855`, `:860`, `:980`, `:983`) têm mutante (6 em `v049-copia-leve-7.json`); sem linha de guarda descoberta.
- **Mutantes** (`bin/forge-mutante` nas specs `v049-copia-leve-7`, `-6`, `v048-forge-copia-origem-2`, `v0481-copia-base`, `v049-gc-auto-no-commit`, `--base 06413348c548e44523ec8342c9c57537a817888f --processos 2`): rc 0, todos morreram, sem sobrevivente; a linha `base=06413348c548e44523ec8342c9c57537a817888f mb=06413348c548e44523ec8342c9c57537a817888f rev=6db05c5ac863b36b36c4eb5dccb9c34d7dc17982` confere. A cauda da saída mostra `morreu` em todos os mutantes listados (guardas `:983`, `:980`, `:860`, `:858`, `:853`, `:864`, `:672`, `:970`, `:943` a `:956`, `:215`, `:208`, `:221`, `:203`, `:990`, `:992`); os dois primeiros da spec nova (`:823`, `:855`) ficam fora da cauda e valem pelo rc 0, que só sai com todos mortos. A 1.ª tentativa saiu rc 2 por carga acima do teto e foi repetida com folga.
- **Janela de carga** (cgroup, `cpu.stat`, sem `cpu.pressure`): `usage_usec` 97003749734 no início e 97630005819 no fim da rodada de mutantes; a ferramenta só rodou com `load1/nproc` abaixo do teto 0.75.
- **Suíte inteira:** não rodada à mão (PARECER-LE-O-CI); vale o run do head.

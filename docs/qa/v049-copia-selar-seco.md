---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-seco
commit: 19b456e3802b93054c656bbbd8df793645abf5ab
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (PR 1653, P2b da cópia leve: `forge-copia deps --selar --seco`, E1.3297)

Escopo: `b673bde27..19b456e38` (1 commit de código): `bin/forge-copia` (`selar`, `conferir_espera`, `confere`, `fora_da_copia`, `stacks`, `modelo.conferencia`), `stacks/node-react/instalar.json`, classe `Selar` em `tests/test_forge_copia_deps.py` (19 testes), 7 specs de mutantes novas (50 mutantes) e 3 specs antigas realinhadas. O head da branch (`e9b51d305`) só acrescenta os pareceres de review e segurança; o código é o do `commit:`.

- ci: 19b456e3802b93054c656bbbd8df793645abf5ab verde via e9b51d3055252389acbe56f7bef9fb57ae0dad03

`gh pr checks 1653` no run do `e9b51d305` (diff para o `19b456e38` só em `docs/reviews/` e `docs/security/`): suíte 3.12 partes 1 a 10, python 3.14, `bateria (passos)`, `bateria (verificações longas)`, instalação, teto de pulados, `catraca` e `catraca (conferência)` verdes; `mutação (lista das specs)` e as 10 specs do diff (7 novas e 3 realinhadas) verdes. Vermelhos só `bateria` e `bateria (pareceres)`, que esperam os pareceres (fora da leitura do CI).

## Achados
- A1 (bloqueante) bin/forge-copia:682 · link que passa por outro link escapa de `fora_da_copia` (só texto): `dm/s -> .` e `dm/o -> s/../..` saem `promoveria`, embora o alvo real fique fora da cópia. Reproduzido, nenhum teste o cobre; a correção leva o teste (vermelho antes do verde)
- A2 (bloqueante) tests/test_forge_copia_deps.py:561 · a classe `Selar` não cobre os três casos de abuso já achados pelos outros portões: `git` falso no PATH (o teste do PATH só põe node e npm), nome de espera com byte de controle na saída crua e `.forge`/`deps-espera` trocado por link; cada correção entra com o seu teste
- A3 (recomendado) stacks/node-react/instalar.json:1 · o `--cobertura` aponta este texto (`modelo.conferencia`) sem mutante; o teste lê o arquivo real e confere o valor, então um mutante que apague a chave cairia: declare-o numa spec

## Critério → teste → resultado
O pedido não traz `CA-n` para esta etapa; as obrigações são as do desenho (C7, P2.*, referências do código e do teste) e as das regras de opção.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C7 espera íntegra promoveria, nada escrito | `Selar.test_espera_integra_promoveria_sem_escrever_nada` | fotografia byte a byte da árvore | passou |
| C7-cond-2 registro no esquema | `test_registro_fora_do_esquema_recusa` | campo a mais, tipo, `../x`, lockfile fora | passou |
| P2.10 tetos e aninhamento | `test_registro_e_manifesto_grandes_ou_aninhados_recusam` | 64 KiB e 64 MiB, 200 mil níveis | passou |
| P2.1 chave recomposta | `test_chave_recomposta_diferente_do_nome_recusa` | nome de outra chave | passou |
| C7-cond-3 número de árvores | `test_arvore_a_mais_e_a_menos_recusa` | zero e uma a mais | passou |
| P2.6 links | `test_link_de_pasta_ou_para_fora_recusa` | absoluto, `../..`, espera e `deps-espera` como link | passou; link encadeado não coberto (A1) |
| P2.5 config link ou FIFO | `test_config_como_link_ou_fifo_recusa` | FIFO não pendura | passou |
| P2.11 conferência | `test_lockfile_sem_conferencia_recusa`, `test_arquivo_de_conferencia_diferente_do_lockfile_recusa`, `test_confere_so_com_objetos_dos_dois_lados`, `test_conferencia_fora_do_formato_e_invalida` | sem declaração, entrada a mais, byte a mais, objeto vazio | passou |
| manifesto | `test_manifesto_diferente_da_pasta_recusa` | arquivo trocado | passou |
| P2.12 / P2.3 sandbox | `test_dentro_do_sandbox_sai_2_sem_ler`, `test_estado_que_cruza_o_sandbox_recusa_antes_de_ler` | rc 2 sem saída | passou |
| P2.2 sem programa do PATH | `test_nao_roda_programa_do_path` | PATH vazio; node e npm falsos | passou; `git` falso não coberto (A2) |
| regra de opções | `test_regra_de_opcoes` | sem `--seco`, destino, fora do repositório | passou |
| nome, em escrita, sem esperas | `test_nome_fora_do_formato_espera_sem_registro_e_sem_esperas` | `lixo`, sem registro, sem pasta | passou |
| `instalar.json` inválido | `test_instalar_json_invalido_sai_1` | rc 1, sem Traceback, também no `--instalar` | passou |
| projeto: `.forge/deps-espera` | `test_no_projeto_a_espera_fica_em_forge_do_projeto` | raiz do projeto | passou |
| stack certa entre várias | `test_stack_da_espera_e_a_do_lockfile_com_modelo` | sem modelo; outro lockfile | passou |

## Vermelho antes do verde (classe `Selar`)
`bin/forge-testes --vermelho b673bde27 --modulos tests.test_forge_copia_deps`, rc=0:
```
vermelho: base=b673bde27d1e head=e9b51d305525 módulos=test_forge_copia_deps (restrito por --modulos)
contagem: não prova (passa na base)=38; prova (API ausente)=1; prova (asserção)=19
```
Os 19 `Selar.*` provam (1 por API ausente, 18 por asserção); os 38 que não provam são da classe `Modelo` e de outras que já existiam, sem teste novo nelas. Nenhum teste cai no head.

## Mutação
- Specs: 7 novas (`tests/mutantes/v049-copia-selar-seco.json` e `-2` a `-7`; 8+8+8+8+8+8+2 = 50 mutantes) e as 3 antigas realinhadas (`v049-copia-leve-1`, `v049-copia-limpar-seco`, `v049-copia-varrer-seco-2`, só o trecho `de` que ganhou `"deps"`). A mutação vale pelo job do CI no mesmo código: as 10 specs do diff passaram no run do `e9b51d305`.
- Conferência da lista contra o diff, `bin/forge-mutante --cobertura --base b673bde27`: as linhas de guarda novas de `bin/forge-copia` (`ler_teto`, `fora_da_copia`, `confere`, `conferir_espera`, `selar`, opções do `main`, 343 de `modelo_valido`, 642 de `stacks`) saem "coberta"; sobra só o `texto sem mutante` do `instalar.json` (A3) e `spec editada` das 3 antigas, as alinhadas. Nenhuma linha de guarda sem mutante.
- Sobrevivente: nenhum no CI. A lista não declara mutante para o resolver textual contra link encadeado porque o código não o resolve (A1): é o buraco do código, não da lista.

## Defeito provado (bug alto, A1)
Reproduzido sem tocar a branch: teste descartável em `$TMPDIR` da sessão que estende `Selar` (`os.symlink(".", espera/dm/s)`, `os.symlink("s/../..", espera/dm/o)`, `remanifesta()`, `selar()`): saída `promoveria <chave> (espera ...)`, rc 0. Esperado: `recusaria ... link absoluto ou para fora da cópia (o)`. Causa: `fora_da_copia` faz `normpath` do texto sem saber que `s` é link; o alvo real de `o` é o pai da cópia. Responsável: `backend-developer` da stack Python do Forge. Arquivo de bug não criado: o portão paralelo não escreve na branch além do parecer; o achado A1 o descreve.

## Outras provas
- Os 3 portões leem o mesmo head de código; os achados do review e da segurança (nomes crus, `git` pelo PATH, `.forge` trocado por link) não se repetem aqui e entram no A2 só como casos de teste que faltam.
- Acessibilidade e E2E de navegador: n/a (ferramenta de linha de comando).
- Janela de carga: n/a (nenhuma rodada de velocidade nem E2E; as provas à mão rodaram em cerca de 40 s).
- Teste que não rodou: nenhum pulado na classe `Selar` (19 de 19 executados no vermelho, H=ok).

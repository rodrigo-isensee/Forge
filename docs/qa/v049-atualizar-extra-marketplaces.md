---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-extra-marketplaces
commit: cf17fe76029709cf25e4d4d5fc1346dc0dd9472c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (E1.2547), PR 1562, forge atualizar com extraKnownMarketplaces.forge de outra fonte

- ci: cf17fe76029709cf25e4d4d5fc1346dc0dd9472c verde

`gh api .../commits/cf17fe76.../check-runs`: suíte 1/10 a 10/10, instalação, mutação (lista das specs e specs do diff), bateria (passos, pareceres, verificações longas, python 3.14), catraca, catraca (conferência) e teto de pulados em success; só os `espera parecer` ficam de fora. O head do PR (50de037a) só soma os pareceres de review e segurança; `gh pr checks 1562` nele: 23 pass, 5 skipping, único pendente `bateria (espera parecer)`.

Diff conferido: `4ca93c96..cf17fe76` (`bin/forge-atualizar`, `tests/test_atualizar.py`, `tests/test_forge_atualizar_extra_marketplaces.py`, a spec de mutantes do pedido, fragmento do changelog). Obrigação: parar antes de mexer na develop e no plugin quando `extraKnownMarketplaces.forge` (usuário ou gerenciada) declara fonte diferente de git + endereço com `.git` + ref da tag nova, sem editar o arquivo e com os dois caminhos na mensagem.

## Critério → teste → resultado
Os ataques da etapa, com a CLI falsa que recusa o `marketplace add` da tag (a recusa da CLI real, como no arquivo de falha do harness):

| Critério (ataque) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| U1 git + url + ref `main` (o caso do defeito) para antes de mexer, com os comandos certos | `DeclaradaNoUsuario.test_git_url_na_main_para_antes_de_mexer_com_os_comandos_certos` | rc 1, nenhum `marketplace add`, develop local não anda (remoto 1 à frente), sem ponto de retorno, caminho do arquivo e fonte na saída, sem marca de gerenciada | vermelho na base (asserção), passou |
| U2 `github` + repo sem ref | `test_github_repo_sem_ref_tambem_para` | forma de fonte sem `url`/`ref` | vermelho na base, passou |
| U3 mesma url, outra tag | `test_fixada_em_outra_tag_do_mesmo_endereco_para` | só a ref difere | vermelho na base, passou |
| U4 outra url, mesma tag | `test_outro_endereco_com_a_mesma_tag_para` | só a url difere | vermelho na base, passou |
| U5 fonte exata que a CLI grava (controle) segue e atualiza | `test_a_fonte_exata_da_troca_segue_e_atualiza` | sem falso positivo; `.git` normalizado | passou (passa na base por desenho: controle negativo) |
| Configuração gerenciada: arquivo e pasta `.d`, com a marca e "peça a quem a administra" | `DeclaradaNaConfiguracaoGerenciada.test_arquivo_gerenciado_e_a_pasta_d_contam_e_sao_marcados` | duas origens, ordem, marca | vermelho na base (API ausente), passou |
| Arquivo ausente, JSON quebrado ou fonte exata: nada achado | `test_sem_entrada_ou_com_a_fonte_exata_nada_e_achado` | `{` inválido, exata | vermelho na base (API ausente), passou |
| Fonte que não é objeto (string) conta como outra | `test_fonte_que_nao_e_objeto_e_achada` | tipo errado | vermelho na base (API ausente), passou |
| Não edita o settings (segurança) | `assert_parou_antes_de_mexer` e a sonda do parecer de segurança | sem escrita, develop intacta | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 4ca93c96 --modulos tests.test_forge_atualizar_extra_marketplaces`:

```
vermelho: base=4ca93c9602d3 head=50de037a6c03 módulos=test_forge_atualizar_extra_marketplaces (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v049-atualizar-extra-marketplaces.md, docs/reviews/..., docs/security/...
contagem: não prova (passa na base)=1; prova (API ausente)=3; prova (asserção)=4
```

O 1 que passa na base é o controle U5. Módulo `tests.test_atualizar` (harness adaptado: o settings do usuário perde a entrada e a CLI falsa responde `marketplace list --json`; as asserções do estado de retorno passam de escopo `user` para `outro`): `contagem: não prova (passa na base)=108; pulado=3`, saída 1 do `forge-testes`. Esperado: são ajustes do harness para o novo comportamento, não teste de regra novo; a regra vem do módulo novo, acima. Rodei os dois módulos no head: 8 testes OK e 111 testes OK (3 pulados já existentes, fora do diff).

## Mutação no diff
Local, `bin/forge-mutante tests/mutantes/v049-atualizar-extra-marketplaces.json --processos 4`, recusou pela carga sem rodar nada: `load1/nproc 1.00 no teto 0.75 ou acima`. Vale o check do CI `mutação (specs do diff) (tests/mutantes/v049-atualizar-extra-marketplaces.json)`: success no commit cf17fe76, os oito mutantes mortos. `bin/forge-mutante --cobertura --base 4ca93c96`: toda condição mudada (`bin/forge-atualizar:128, 135, 136, 141, 383` e o `except` da leitura) com mutante declarado e nenhuma linha sem cobertura. Li cada um contra o teste que o mata: o do `.git` (:128) cai no controle U5 (o endereço duplicaria `.git`), o do `isinstance` (:135) cai na fonte-string, o da marca (:141) cai em U1 (a marca aparece no arquivo do usuário), o da parada (:383) cai em U1.

## Cenários, permissões e abuso
- Permissão: a pasta gerenciada é só lida; o texto manda pedir a quem administra. Nenhuma escrita (provado nos testes e na sonda do parecer de segurança).
- Entrada inválida: JSON quebrado ou sem a chave é ignorado (cobertura acima).
- Falha da API: CLI falsa recusando a tag; a saída é 1 e a develop não anda.
- Acessibilidade e E2E de navegador: não se aplicam (CLI de terminal).

## Observações (não bloqueiam; já têm cartão pelo review)
- O 1.º `add` da tag grava a entrada git+ref no settings do usuário, e o `add` da tag seguinte é recusado: a atualização depois da 1.ª para aqui com a mensagem certa, e o caminho 2 pede edição à mão (cartão do review A1).
- O `forge atualizar --fixar` não passa pela nova parada (review A2): coberto como cartão, sem defeito novo no diff.
- Controle ESC na fonte mostrada (segurança A1): sem exploração realista, recomendado já registrado.

## Provas
- Vermelho: saída colada acima (`forge-testes --vermelho 4ca93c96`).
- CI: check-runs do commit cf17fe76 todos success fora os `espera parecer` (PARECER-LE-O-CI).

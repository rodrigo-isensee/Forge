---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-origin-proprio
commit: 4cf4be959ad578e00b93d8e748927f73d84efda0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-copia-base-origin-proprio

Escopo: E1.3993, PR 1821 (corte K1 do cartão COPIA-LEVE-DISCO), delta de `001483881` a `4cf4be959`. Referência: modelo de ameaças da E1.3982 (M1 a M8, A1 a A14).

- ci: 4cf4be959ad578e00b93d8e748927f73d84efda0 verde

## Gatilhos
Gatilhos: git fora do sandbox sobre repositório que o agente escreve, URL de origin (configuração).

## Resumo
Aprovado. M1 a M6, que bloqueiam o merge, estão no código e com teste; M7 e M8 entraram neste PR, nada fica para outro corte.

| Mitigação | Código (`bin/forge-copia`) | Prova |
|---|---|---|
| M1 | `:166`, usada em `:2014` | `test_git_dentro_do_git_nao_e_servido`; `test_config_hostil_do_principal_nao_executa_nada`, com dois controles positivos |
| M2 | `:2000-2005`; antes da URL e em `:2038`; de novo em `:2010` | `test_git_com_commondir_link_ou_arquivo_recusa` e os dois testes do commondir que aparece ou some no meio |
| M3 | `:2016` | `test_principal_raso_ou_sem_refs_do_origin_nao_vira_base_vazia` |
| M4 | `:1991-1997` | `test_url_fora_da_lista_nao_cria_nem_serve_base`; `test_github_sem_rede_nao_cai_no_modo_local` |
| M5 | `:163`; a mesma função em `:2035` e `:2069` | os testes da classe `Lista`, na criação e no uso |
| M6 | `:1235`, `:2037`, `:2070`, `:2125` | `test_credencial_da_url_nunca_sai_na_tela`; limite no A1 |
| M7 | `:1952-1982`; teto da leitura em `:2027` | FIFO, corte por SIGTERM e SIGHUP, sinal dentro da criação do processo: nenhum processo vivo |
| M8 | `:2101-2107`, `:2119` | classe `Disco`, nos dois modos; o `--desligar` segue valendo |

- Os testes de A7, A8, A13 e A14, que também bloqueiam, existem e passam. `--no-tags` e `--prune` (A11, A12) entraram.
- Afrouxa regra? Não. O delta não toca `tests/config.json`, hooks, regras nem workflows. O `fsck`, as recusas no sandbox e as de link valem nos dois modos; o origin do GitHub, privado ou não, segue só pela rede (a D4 continua aberta). A lista de origins cresce, mas nenhum git recebe a URL nova. No teste antigo da lista só mudaram os dois casos previstos na seção 4 do modelo; as três specs antigas mudaram só o trecho procurado, com a mesma guarda.

## Achados
- A1 (recomendado) bin/forge-copia:1235 · não explorável: a senha com espaço ou barra crus na URL do origin não é mascarada e sai no aviso; quem lê o aviso já lê a mesma senha em claro no .git/config. Cartão: na recusa por forma, imprimir só o host ou nada da URL.

## Sondas

## Detalhe dos achados
A1 · evidência: `sem_credencial` com `https://u:p q@h/a` e `https://u:p/q@h/a` (valores fictícios) devolveu a URL inteira; com `https://u:p@q@h/a` e `https://tok@h/a`, mascarou. O limite já existia antes do PR, que melhorou o caso da senha com `@`. Severidade informativa · esforço P · dono: `tech-lead`.

Sondas próprias, em repositórios temporários com o git 2.53.0:
- Commit não enviado posto em `refs/remotes/origin/develop` do principal: entra na base (aceito no A11), mas a cópia nova traz o `origin/develop` do servidor, e o `limpar --seco` segura a cópia que tem esse commit ("tem commit fora da origem").
- `info/grafts` escondendo o pai de um commit: rc 1, sem base.
- Principal que perde todas as refs com a base já criada: rc 1 e aviso; a base fica sem refs, com a marca e os objetos; o clone seguinte sai íntegro (`fsck` 0) e a base se refaz quando as refs voltam. Sem dano.
- `refs` do principal como link para outro repositório, com alternates para os objetos dele: os commits do outro entram na base deste origin. São objetos verdadeiros, na base do próprio projeto; a do outro projeto não é tocada, porque a URL sai da config protegida. Só daria leitura nova se o repositório alvo fosse vedado à leitura do agente e legível fora do sandbox, caso que não procurei nas máquinas reais. Registro como limite, sem achado.
- 9 escritas de `github.com` (caixa, porta, ponto final, subdomínio, usuário, barra dupla): nenhuma foi ao modo local.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Rodados aqui: `tests.test_forge_copia_base` (82 testes, OK) e as sondas acima. Suíte inteira e mutação: CI do PR 1821 no head, verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.
Lacunas: `gitleaks` ausente no ambiente (o diff foi lido inteiro no código e nos testes, e só traz credencial fictícia); sem prova de tempo e disco num repositório de mais de 1 GB nem de `commit-graph` forjado; a troca do `.git` entre a segunda conferência e o fetch segue possível, limitada pela conferência de hash.

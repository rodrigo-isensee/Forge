---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tropecos
commit: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (forge atualizar sem tropeços, PR 1107, E14.1113)

Escopo: só o diff `df18e74d...4feaa6c1` (bin/forge-atualizar, bin/forge-testes, testes, mutantes, fragmento do changelog).

- ci: 4feaa6c1bdbd5003c1a931003429e8d8257e54ce verde

(`gh pr checks 1107`: 23 pass, 5 skipping, 1 pending só na `bateria (espera parecer)`; run 46676148170 com headSha igual ao Revisar-sha.)

## Gatilhos
Gatilhos: comando do dono que lê configuração do projeto (settings da marketplace) e monta texto de comando para o terminal

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com evidência:

- **Injeção pelo nome de arquivo listado** (`bin/forge-atualizar:49`, uso em `:297`): os nomes vêm de `git status --porcelain` e só são impressos, nunca executados nem interpolados em comando. O git cita em C todo nome com caractere de controle, também com `core.quotePath=false`. Sonda executada num repositório descartável em `$TMPDIR/sonda240` (já apagado): arquivos com ESC (`a\033[31mX`), quebra de linha (`b\nc`) e espaço saíram como `"a\033[31mX"`, `"b\nc"`, `"d e"` nas duas configurações; nenhuma sequência de terminal chega crua ao dono.
- **Injeção pela versão lida do settings** (`bin/forge-atualizar:64`): o `ref` só é aceito se `fv.versao_de` casa por inteiro com `v?N.N.N` (`bin/forge_versoes.py:31`, `re.fullmatch` após `strip`), e só é impresso (`:80`); nunca entra em comando executado. JSON malformado, chave ausente ou tipo errado caem no `except` e não contam como presa (teste `test_sem_ref_ou_na_versao_nova_segue`). A checagem roda antes de baixar a tag e de criar branch (`:313`), sem efeito colateral.
- **Caminho mostrado ao dono** (`bin/forge-atualizar:40`): `RAIZ/bin/forge` e `RAIZ/scripts/instalar-atalho.sh` passam por `shlex.quote`; o `sub` é sempre literal do próprio código (`atualizar`, `salvar`, `desfazer`). Nenhum dado do projeto entra nesse texto.
- **Recusa dentro do Claude** (`bin/forge-atualizar:283`): continua a primeira ação depois do parse das opções, antes de `tem_terminal`, do projeto e de qualquer git; recusa com ou sem `--sim` e sai 2. Só o texto mudou. O teste `ForaDoPath.recusa_dentro` confere saída 2 e zero chamadas ao `claude`; a guarda da árvore suja com `--sim` segue coberta pelo mutante M4 realinhado (`tests/mutantes/atualizar-sem-pergunta.json`).
- **Saídas sugeridas**: `git stash push --include-untracked` e `forge desfazer` são escolha do dono, no terminal dele; nada é executado pelo comando.

Testes rodados localmente no Revisar-sha: `tests.test_atualizar_tropecos` e `tests.test_atualizar.AtualizarSemPergunta` (14 testes, OK, 1 pulado já existente). A suíte inteira vale pelo CI acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de segredo, SAST e dependências não estão no PATH deste ambiente (lacuna registrada; não instalo, `R-CUSTO`); o diff não traz dependência nova nem credencial, conferido por leitura.

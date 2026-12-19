---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 84a3cad484d3f67d917f35e2c2a899c689870556
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (E1.2905), revalidação do PR 1588

Volta por delta: a rodada anterior (parecer em e680e4ec, sobre 5cc1a74f) fica no git. `forge-check parecer delta` de 5cc1a74f a 84a3cad4: no domínio `bin/forge-atualizar`, `bin/forge-init` e `bin/forge-testes`; fora dele o fragmento do changelog, as três specs de mutantes e `tests/test_forge_atualizar_extra_marketplaces.py`, lidos onde provam A1 a A4. Lido na cópia `forge-copia clone --revisao`.

- ci: 84a3cad484d3f67d917f35e2c2a899c689870556 verde
- afrouxamento real: não (o delta só acrescenta recusas no forge-init e troca a leitura do settings do projeto por uma mais estrita; nenhuma guarda sai)

`gh pr checks 1588` no Revisar-sha (run 50422498097, head 84a3cad4, success): suíte 10/10, instalação, bateria (passos, pareceres, verificações longas, python 3.14), mutação (lista e as 5 specs do diff, a `-3` nova inclusa), teto de pulados, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, à espera deste parecer. Rodado à mão: `tests.test_forge_atualizar_extra_marketplaces`, 34 testes, OK.

## Gatilhos
Gatilhos: segredos-e-configuracao (`extraKnownMarketplaces` no settings do usuário e do projeto), codigo-executado-fora-do-sandbox (`forge atualizar`, `forge-init`, `forge adotar`).

## Estado dos achados anteriores
- A1 (bloqueante): fechado. `recusar_link` (`bin/forge-init:166-185`) roda antes do laço e recusa link em qualquer pasta do caminho de cada arquivo do modelo e do `settings.local.json`; o Python do mesclar também olha a pasta (`bin/forge-init:100`). Sonda S1 refeita: `.claude` link para o `.claude` do HOME fingido dá rc=2, "Nada foi mudado", settings do HOME igual. Testes `test_pasta_claude_que_e_link_para_o_do_home_e_recusada`, `test_sonda_seguranca_s1_python_do_mesclar_recusa_pasta_claude_link`, `test_pasta_do_modelo_que_e_link_e_recusada_mesmo_sem_forcar`.
- A2 (bloqueante): fechado. Com `--forcar` todo arquivo final é estrito (`bin/forge-init:173`), e o `settings.json` e o `settings.local.json` são estritos sempre (`:182`, `:185`). Sonda S2 refeita (arquivo link e pasta link, com `--forcar`; `settings.local.json` link com e sem `--sem-versionar`): rc=2 e settings do HOME igual nos quatro. Testes `test_sonda_seguranca_s2_settings_link_para_o_do_home_com_forcar`, `test_forcar_recusa_link_em_qualquer_arquivo_do_modelo`, `test_settings_local_que_e_link_e_recusado`.
- A3 (recomendado): fechado. O `autoUpdate` vem da entrada, irmão de `source` (`bin/forge-atualizar:205`); S3 refeita: usuário `true` e projeto `false` dá "outra fonte", `true`/`true` dá "mesma fonte". Teste `test_nota_do_projeto_le_o_auto_update_no_nivel_da_entrada`.
- A4 (recomendado): fechado. `_entrada_no_settings` lê por `fv._ler_limitado` com teto de 1 MiB, sem seguir link e só arquivo regular (`bin/forge-atualizar:190`); S4 refeita com `RLIMIT_AS` de 600 MB e o settings do projeto link para `/dev/zero`: nota vazia, sem `MemoryError`. Teste `test_settings_do_projeto_link_ou_grande_nao_e_lido`.

## Achados
- A5 (recomendado) bin/forge-init:173 · sem --forcar, link no arquivo final de fora do settings passa por "o existente é mantido", mas link pendente falha no -e de :204 e o preencher grava pelo link: CLAUDE.md pendente cria o ~/.claude/CLAUDE.md, .githooks/pre-push cria executável fora do projeto (S5).

## Sondas

## Detalhe dos achados
**A5** (baixa). Evidência: `bin/forge-init:173` só recusa o último componente com `estrito=1`; para os outros arquivos do modelo, sem `--forcar`, a premissa do comentário (`:165`, "o arquivo existente só é mantido") falha no link pendente, porque `[ -e "$alvo" ]` (`:204`) segue o link e dá falso; `preencher` (`open(alvo, "wb")`) cria o alvo e `:209` faz `chmod +x` nele. Caminho: quem tem PR mesclado no projeto (Q2), ou o dono de um repositório que o usuário adota (`bin/forge-adotar:312` roda o forge-init sem `--forcar`), commita `CLAUDE.md` ou `.githooks/pre-push` como link para um caminho inexistente no HOME. Ganho limitado: o conteúdo gravado é o modelo do Forge (no adotar, com o comando de pronto detectado no repositório), só onde nada existia; o `~/.claude/CLAUDE.md` passa a valer em todas as sessões da máquina. Não é o V4.3 (que é do settings), por isso não bloqueia. Sondas fora do bloco: S5, `CLAUDE.md` link para `<home>/.claude/CLAUDE.md` inexistente, `forge-init --nome Demo --sem-sandbox <p>`, obtido rc=0 e o arquivo criado no HOME com 48 linhas; S5b, `.githooks/pre-push` link para `<home>/bin/git`, obtido rc=0 e `<home>/bin/git` criado com modo 755. Correção mínima: em `recusar_link`, tratar link pendente no arquivo final como estrito (`[ -L "$parte" ] && [ ! -e "$parte" ]` recusa) ou, no laço, `[ -e "$alvo" ] || [ -L "$alvo" ]` em `:204` para mantê-lo; teste com link pendente num arquivo do modelo fora do settings. Fora do laço, pelo mesmo padrão e sem conteúdo do atacante: o `printf >` do `.forge/versao` e o `>>` do `.gitignore` seguem link; cabe na mesma correção ou num cartão. Esforço P. Dono: devops-engineer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais em bash e Python em HOME e projeto fingidos no scratchpad, sem rede. Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (o delta não traz workflow, dependência nem segredo).

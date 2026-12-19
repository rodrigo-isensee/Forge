---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 3a16f6a57ac200889c86f3ddc5c5556948498b82
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (E1.2913), revalidação do PR 1588

Volta por delta: a rodada anterior (parecer sobre 84a3cad4) fica no git. `forge-check parecer delta` de 84a3cad4 a 3a16f6a5: no domínio só `bin/forge-init` (uma linha, `:204`); fora dele `tests/test_forge_atualizar_extra_marketplaces.py` e `tests/mutantes/v049-atualizar-fonte-marketplace-4.json`, lidos onde provam o A5. Lido na cópia `forge-copia clone --revisao`.

- ci: 3a16f6a57ac200889c86f3ddc5c5556948498b82 verde
- afrouxamento real: não (o delta só acrescenta `[ -L "$alvo" ]` à condição de "mantido"; nenhuma guarda sai e o `recusar_link` fica igual)

`gh pr checks 1588` no Revisar-sha (run 50478547922, head 3a16f6a5): suíte 10/10, instalação, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), mutação (lista e as 6 specs do diff, a `-4` nova inclusa), teto de pulados, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, à espera deste parecer. Rodado à mão: `tests.test_forge_atualizar_extra_marketplaces`, 35 testes, OK.

Gatilhos: segredos-e-configuracao (`extraKnownMarketplaces` no settings do usuário e do projeto), codigo-executado-fora-do-sandbox (`forge-init`, `forge adotar`).

## Estado dos achados anteriores
- A1 a A4: fechados na rodada anterior; o delta não toca o que os fecha.
- A5 (recomendado): fechado. Sem `--forcar`, link pendente no arquivo final conta como existente (`bin/forge-init:204`, `[ -e ] || [ -L ]`) e é mantido, sem `preencher` nem `chmod +x`; com `--forcar` o `recusar_link` já recusa (`:173`). Sondas S5 e S5b refeitas em HOME e projeto fingidos: `CLAUDE.md` link para `<home>/.claude/CLAUDE.md` e `.githooks/pre-push` link para `<home>/bin/git`, ambos inexistentes, `forge-init --nome Demo --sem-sandbox <p>`: rc=0, "mantido", link intacto, nada criado no HOME. Teste `test_link_pendente_em_arquivo_do_modelo_nao_cria_nada_fora_do_projeto`, guardado pela spec `tests/mutantes/v049-atualizar-fonte-marketplace-4.json` (a troca para só `-e` faz o teste cair; job em pass).

Fora do delta e já descrito na rodada anterior, sem conteúdo do atacante: o `printf >` do `.forge/versao` (`:250`, `:254`) e o `>>` do `.gitignore` (`:282`) seguem link; fica como cartão ao devops-engineer, não bloqueia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, sondas locais em bash em pastas fingidas no scratchpad, sem rede. Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (o delta não traz workflow, dependência nem segredo).

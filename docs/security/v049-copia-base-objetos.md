---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 7b3df60152aee0d93b91992b1abb006b256b2a7e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1487, corte C1, base de objetos fora do sandbox), revalidação da volta 1 (E1.2167)

Volta 1, no head 7b3df601, só o delta desde 1f754584 (a rodada anterior está no git, commit b5809b23). Delta lido no domínio: `bin/forge-copia:62-71,777-785,808-809,828-839,854,858` (b40202e0 e 7b3df601); fora do domínio, `tests/test_forge_copia_base.py` (classes `Veneno` e `Cruzamento`) e os mutantes `tests/mutantes/v049-copia-leve-1,4,5.json`. Depois de 7b3df601 a branch só ganhou 61293609 (só `docs/devops/`).

- ci: 7b3df60152aee0d93b91992b1abb006b256b2a7e verde
`gh run view 49355135979` (CI): suíte 1-10/10, baterias, instalação e teto de pulados em success; Catraca e Obsoletas em success. Teste de abuso rodado na cópia: `python3 -m unittest tests.test_forge_copia_base`, 22 testes OK.

## Gatilhos
Gatilhos: execução de git fora do sandbox, escrita fora do allowWrite (pasta de estado), dado lido de pasta que o agente escreve (repositório principal)

## Achados anteriores
- A1 (bloqueante, `bin/forge-copia:839` da rodada anterior): corrigido. `conferir` (`bin/forge-copia:828-839`) roda no `.novo` depois do clone e da config (`:858`), antes do `os.rename` (`:862`): recusa `.novo` com `objects/info/alternates` (`:833`) e roda `fsck --full --no-dangling` pelo `git_fora` (ambiente positivo, `GIT_NO_REPLACE_OBJECTS=1`, sem configuração global) (`:836`); falha apaga o `.novo` e sai 1. A base já existente sem `forge.conferida` passa pelo fsck antes do fetch (`:854`). A marca fica na config da base, fora do que o agente escreve; o fetch seguinte vem do origin https e o index-pack confere o hash. Testes: `Veneno.test_objeto_trocado_no_principal_nao_chega_a_base` (a S1 da rodada anterior, agora rc 1, sem base e sem `.novo`), `test_novo_que_depende_do_principal_nao_vira_base`, `test_base_sem_a_marca_passa_pelo_fsck_antes_do_fetch`.
- A2 (recomendado, `bin/forge-copia:805` da rodada anterior): corrigido. A recusa vale nas duas direções (`:808`) e `livres_no_sandbox` lê também `.claude/settings.local.json` do repositório e `~/.claude/settings.json` (`:781-782`). Testes: classe `Cruzamento` (allowWrite dentro da pasta de estado nos três settings, o do Forge, link pelos dois lados, trava como link).

## O que foi conferido além dos testes do autor
Sondas locais em pasta temporária, sem rede (o `file://` só na sonda, como no teste), contra o código de 7b3df601:
- S3: blob trocado servido pelo `objects/info/alternates` do principal (o objeto verdadeiro removido do principal): rc 1, fsck acusa o pacote do `.novo` como corrompido, sem base e sem `.novo`.
- S4: objeto árvore (não blob) trocado no principal: rc 1, sem base e sem `.novo`. O fsck confere o pacote final, então a origem do objeto falso (solto, alternates, tipo) não importa.
- S5: allowWrite igual à pasta de estado no `settings.local.json`: rc 2, nenhum git rodou.
- S6: allowWrite com `~` e `..` no settings do usuário que cai dentro da pasta de estado: rc 2, nenhum git rodou.

Para o `tech-lead` (estilo, não segurança): a docstring de `livres_no_sandbox` (`bin/forge-copia:778-779`) ainda cita só os settings do Forge e do repositório. Residual sem caminho de ataque (não é achado): allowWrite vindo de settings gerenciados do administrador não é lido; o agente não os escreve, e a pasta de estado padrão fica fora deles. O requisito para o C3 e o C4 da rodada anterior (o atalho roda o `forge-copia` do plugin vigente com `-I`) segue valendo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta (`forge-check parecer delta` e `git diff 1f754584 7b3df601`), `unittest` do teste novo, quatro sondas locais (S3 a S6). Não se aplicam a este delta: `gitleaks` (nenhum segredo no diff lido), `zizmor` e `actionlint` (sem workflow), `osv-scanner` (sem dependência nova).

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1337, PR 2033 (rascunho no primeiro commit), volta 1

Delta lido: `8c982feae25cd3fcf336aeffd376fa6a709dd5a5..ed4382eaf1feb51373dd3daaba3d1e9dd8d9a670` (`forge-check parecer delta`; no domínio, `agents/tech-lead.md` e `bin/forge-abrir-pr`). O head deste parecer só acrescenta o merge da develop `09edac6ee609e39d2ae9f36a74481c164a04fc41`: o diff contra a develop tem o mesmo patch-id antes e depois.

- ci: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052 verde

Gatilhos: nenhum da lista; revisão pedida pelo brief.

afrouxamento real: não. Toda conferência adiada na abertura segue obrigatória no `--revisao`, e a volta só acrescenta recusas.

## Achados anteriores
- A1, corrigido: a cláusula do modelo voltou igual à da base em `agents/tech-lead.md:17`.
- A2, corrigido: o git do teste novo usa `sem_manutencao(self.env)`.
- A3, corrigido: `agents/tech-lead.md:26` diz "Antes do push final, o autor roda"; a lista do que se roda é a da base.
- A4, corrigido: o head é lido antes das conferências (`bin/forge-abrir-pr:450`), comparado no fim (`:339`) e é ele que vai na marca (`:341`).

## O que foi conferido
Sondas e testes feitos no head lido, antes do merge da develop; a ferramenta é a mesma neste head.

- **Head da marca.** Um commit reprovável, já enviado, foi posto antes de cada uma das 92 chamadas do git de um `--revisao`: as 92 rodadas recusaram, sem editar o PR. Posto durante a leitura do estado do PR, depois da última comparação, a marca cita o head conferido, e não o novo: a revisão não começa no commit não conferido.
- **Head ilegível.** Sem sha, a marca sai como `ainda não` (leitura do código).
- **PR editado.** Só com estado `OPEN` (`bin/forge-abrir-pr:325`). O `gh` 2.106.0, contra um servidor local de mentira, não acha o PR de fork pelo nome da branch, prefere o aberto ao mesclado e devolve `MERGED` ou `CLOSED` quando não há aberto; nesses casos a ferramenta recusa.
- **Credencial.** O `GITHUB_TOKEN` sai do ambiente antes do desvio dos modos (`bin/forge-abrir-pr:479`), e nenhuma chamada do `gh` vem antes disso.
- **Regras.** Os outros textos encurtados pelo diff seguem nas skills para onde apontam; nenhuma regra perdeu força.

Testes nesta cópia: `tests.test_abrir_pr_primeiro_commit`, 10 verdes; `test_modelos_citados`, `test_ambiente_git.LeituraEstatica`, `test_forge.VerificadoresDoAutor` e `test_orcamento_instrucao`, 26 verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais com `gh` falso e `gh pr checks`.

---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1335 (PR 2033, revalidação da volta 1)

Aprovado. Os quatro bloqueantes e o recomendado da rodada anterior fecharam, e o delta não traz defeito novo de comportamento.

afrouxamento real: não. O `--revisao` ficou mais estrito, e o merge segue exigindo CI, catraca e pareceres; o risco que sobra é uma revisão começar sem a linha `Revisão: pronto`, que só o texto do fluxo exige.

Delta lido: `8c982feae25cd3fcf336aeffd376fa6a709dd5a5..ed4382eaf1feb51373dd3daaba3d1e9dd8d9a670`, cinco arquivos no domínio do review. Depois dele, o head 1196342f4439b3ff9a2cfc7cdb5626fa091cd052 só traz a develop 09edac6ee609e39d2ae9f36a74481c164a04fc41 por merge: o diff do PR contra ela tem o mesmo patch-id nos dois heads (849d91c236419a6710caf94753d05dd36acddc1d).

## Achados
- A1 (recomendado) bin/forge-abrir-pr:346 · `r =subprocess.run(` perdeu o espaço depois do `=`; só formato, sem efeito. Correção: `r = subprocess.run(`, se houver outra volta.

## Achados da rodada anterior
| Achado | Correção | Sonda refeita |
|---|---|---|
| A1, "Antes do push" | agents/tech-lead.md:26, "Antes do push final, o autor roda" | S1 verde |
| A2, cláusula do modelo | agents/tech-lead.md:17, frase da develop de volta | S2 verde |
| A3, ambiente do git no teste | `sem_manutencao(self.env)` | S3 verde |
| A4, head não conferido | head lido antes das conferências; recusa se mudou e escreve o guardado | S4 sai com 1, sem chamar o `gh` |
| A5, edição sem PR aberto | exige `state` OPEN antes do `gh pr edit` | mesclado, fechado e sem resposta saem com 1, sem edição |

A S4 virou teste: um commit de spec quebrada é feito e enviado entre a conferência dos mutantes e a do remoto. Com a ferramenta de `8c982feae`, esse teste, o de PR aberto e o do `GITHUB_TOKEN` falham; com a atual, passam.

O `GITHUB_TOKEN` agora sai do ambiente antes do desvio do `--primeiro-commit`, e os três modos chamam o `gh` do mesmo jeito.

## Texto do agente
`agents/tech-lead.md` tem 8.609 caracteres, para um teto de 8.615. Comparado com a base, nenhuma regra sumiu: `gh pr ready` segue preso aos pareceres aprovados no head, e o critério de espera do PR está na skill `esperar-estado`, para onde a linha aponta.

## Testes
Rodados à mão no head lido, ed4382eaf1feb51373dd3daaba3d1e9dd8d9a670:
- `test_abrir_pr_primeiro_commit`, `test_modelos_citados`, `VerificadoresDoAutor` e `LeituraEstatica`: 25 verdes.
- `test_forge_abrir_pr` (a ferramenta sem as opções novas) e `test_orcamento_instrucao`: 88 verdes.

## CI
- ci: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052 verde

Run 52867416922: as dez partes da suíte, a mutação da spec do diff, a instalação e a catraca passaram.

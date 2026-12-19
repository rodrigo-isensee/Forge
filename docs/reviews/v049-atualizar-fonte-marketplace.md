---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 3a16f6a57ac200889c86f3ddc5c5556948498b82
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2914), PR 1588, revalidação no head 3a16f6a5

Revalidação. Li só o delta `forge-check parecer delta docs/reviews/v049-atualizar-fonte-marketplace.md` (revalida: sim), de `84a3cad4` a `3a16f6a5`. No domínio estão `bin/forge-init` (uma linha), a spec nova `tests/mutantes/v049-atualizar-fonte-marketplace-4.json` (M39) e um teste novo em `tests/test_forge_atualizar_extra_marketplaces.py`. O que já estava aprovado em `84a3cad4` fora do delta não foi relido.

afrouxamento real: não

## Parecer
Aprovado. O A5 está corrigido e o M39 morre.

- **A5, corrigido.** A guarda do "mantido" (`bin/forge-init:204`) passou a ser `{ [ -e "$alvo" ] || [ -L "$alvo" ]; } && [ "$forcar" -eq 0 ]`. Agora um link pendente num arquivo do modelo que não é settings (`CLAUDE.md`, `.githooks/pre-push`, `.forge/config.json`) conta como existente. Sem `--forcar` ele é mantido e o `preencher` não grava pelo link. Com `--forcar`, quem recusa é o `recusar_link`, já aprovado no A1. A troca é mínima, aparece antes de qualquer escrita e não mexe nos ramos de settings que vêm antes dela. A causa da S3 ficou fechada.
- **Teste.** `ForgeInitRecusaLink.test_link_pendente_em_arquivo_do_modelo_nao_cria_nada_fora_do_projeto` testa o comportamento, com subTest para `CLAUDE.md` e `.githooks/pre-push`. Ele confere rc 0, que o alvo fora do projeto não existe, que o link continua link e que a saída diz "mantido". Não lê o texto da fonte. No local, com ambiente limpo, `tests.test_forge_atualizar_extra_marketplaces` deu 35 testes, OK.
- **Mutante M39.** A spec `-4` declara um mutante para a única linha de guarda mudada, e ele volta a guarda à forma antiga. O `bin/forge-mutante` local não rodou porque a máquina estava acima do teto de carga, então apliquei o `para` à mão numa cópia (`git archive` do head) e o teste declarado falhou nos 2 subtestes: o mutante morre. No CI, `mutação (specs do diff) (tests/mutantes/v049-atualizar-fonte-marketplace-4.json)` passou.
- **Forma.** O commit `fix(init): ...` segue Conventional Commits em português. O delta de produção tem 1 linha.

- ci: 3a16f6a57ac200889c86f3ddc5c5556948498b82 verde
`gh pr checks 1588` no head deu `pass` em suíte 10/10, nas seis specs de mutação (a `-4` incluída), em instalação, catraca e bateria (pareceres, passos, verificações longas). Só `bateria (espera parecer)` está pendente. Os jobs de push na develop e a cobertura informativa vêm `skipping`.

## Achados
- A4 (recomendado) bin/forge-atualizar:438 · (negocio) com o plugin do usuário abaixo da versão nova, o par do incidente (git ref main × github repo) segue parando com rc 1; o aceite 5 virou só a nota. Dúvida ao dono: isso fecha o aceite 5? (aberto, à espera do dono)

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: 86b48aa2513a66e6c51e2eeef358939cccfa462f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2728, PR 1585, 2º corte da mescla automática, RB3), revalidação do fragmento

Revalidação (R-REVIEW, H3): li só `forge-check parecer delta docs/reviews/v049-mescla-automatica-c2.md`, no intervalo `58322a9a..86b48aa2`. No domínio entrou só `changelog.d/v049-mescla-automatica-c2.md`, uma linha reescrita. Fora desse arquivo, o delta traz só os pareceres de QA e de segurança, que não são do domínio.

afrouxamento real: não. O delta só muda texto do changelog e não toca código, teste, mutante nem regra.

## Parecer
Aprovado. O **A1 (recomendado) da rodada anterior** está fechado para o fragmento. Conferi cada frase do texto novo contra o código do head:
- o status de cada parecer-* é guardado no 3c (`bin/forge-fechar:2657`) e relido logo antes do merge do passo 6, depois das esperas (`:2870`, depois de `checks_do_head_verdes` e de `ler_pr_antes_do_merge`);
- a parada vale para qualquer status de rodada diferente de `completed` (`:2617-2618`);
- o PR que volta a rascunho para nos dois pontos, antes do `gh pr ready` (`:2853-2855`) e na releitura (`:2622`), e o `--disparo` não o põe em pronto;
- a citação afrouxa-regra é procurada no título, no rótulo e em item marcado do corpo (`:2625-2627`);
- se algum parecer-* mudou desde o 3c, o merge para (`:2630`);
- toda leitura que falha para (falha fechada), e todas as paradas usam a frase do passo 6.

Também confere "sem a opção nada muda": o bloco só roda com `automatico=1`. A parte do corpo do PR que o A1 citava (contagens e o A3 em "Ficam para os próximos cortes") continua comigo e entra no texto do fechamento. Não é do diff.

Ferramentas (citadas, sem refazer): no head, os jobs `mutação (specs do diff)` das duas specs passaram, e o shellcheck faz parte da bateria verde. À mão não rodei nada: o delta é só documentação.

- ci: 86b48aa2513a66e6c51e2eeef358939cccfa462f verde
gh pr checks 1585 no head: todos concluídos e verdes, com `instalação (python 3.14)` e `suíte (python 3.12)` 1 a 10. Pendentes, à espera do parecer: `bateria (espera parecer)` e `pareceres`.

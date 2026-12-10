---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-faixas-locale
commit: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.653, PR 1268, conferência de número do forge-fechar em qualquer locale), 1.ª rodada

- ci: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51 verde

## Achados
- A1 (recomendado) tests/test_fechar_faixas.py:43 · os testes por locale não conferem que o en_US.UTF-8 existe e faz o `[0-9]` casar U+0663; numa máquina sem esse locale o bash cai no C e FL-M1 a FL-M3 sobrevivem com o teste verde. Uma pré-condição (pular ou falhar) fecha a lacuna.
- A2 (recomendado) bin/forge-fechar:2294 · o comentário da :171 fixa "número que vai à aritmética usa [0123456789]", mas o `mtime_lock` (:2294) vai à aritmética com `^[0-9]+$` e a :2029 compara com `-ge` sob `[0-9]+`; fonte interna (stat, forge-contador), sem gatilho hoje. Varredura ou checagem que ache `[0-9]` em `=~`.

## Parecer
Aprovado no head 6282aa10 (1.ª rodada).

- Escopo: o diff contra a develop (d7841adc) troca `[0-9]` por `[0123456789]` nas três conferências pedidas: a faixa (`bin/forge-fechar:300`), o `GIT_CONFIG_COUNT` (:173) e o pid e a hora da trava (:2187). Nada além disso no código; 3 linhas de código, um comportamento, dentro do teto H1. Fragmento em `changelog.d/v049-fechar-faixas-locale.md`.
- Defeito reproduzido nesta máquina (bash 5.3.9, `locale -a` com en_US.utf8): com `LC_ALL=en_US.UTF-8`, `[[ ٣ =~ ^[0-9]+$ ]]` casa e `^[0123456789]+$` não; com `LC_ALL=C`, nenhum casa. A correção é a forma certa: a lista explícita não depende da ordem de colação do locale.
- Testes: `test_digito_arabe_indico_e_recusado_em_qualquer_locale`, `test_digito_de_largura_cheia_e_recusado_em_qualquer_locale`, `test_numero_com_sinal_ou_espaco_e_recusado_em_qualquer_locale` (test_fechar_faixas), `test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale` (test_fechar_git_neutro) e `test_trava_com_digito_de_outra_escrita_para_em_qualquer_locale` (test_fechar_trava_pr) rodados um por vez no head: os 5 OK. São de comportamento (rodam o script, conferem o código de saída e a mensagem do ramo de falha), em en_US.UTF-8 e C por `subTest`.
- Guardas: 3 linhas de guarda mudadas, um mutante por linha em `tests/mutantes/v049-fechar-faixas-locale.json` (FL-M1 a FL-M3, de volta ao `[0-9]`), cada um apontando o teste novo do seu ramo. As specs antigas que ancoram nas linhas mudadas (`lote-fechar2-4` S2, `v048-fechar-git-neutro` M8, `v049-fechar-trava-pr` M6) acompanham o texto novo; todo `de` das quatro specs aparece uma vez só em `bin/forge-fechar` (conferido). A mutação é do CI; não rodei mutação local (brief).
- A1 e A2 são recomendações, sem gatilho provado: viram cartão nas ideias depois do merge.
- CI do 6282aa10 verde em `gh pr checks 1268` (runs 47585909582 e 47585909564: suíte 1 a 10, bateria, instalação, catraca da conferência, teto de pulados), fora `bateria (espera parecer)`, pendente por desenho.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 59165572f0365d159bf45a59e14bed4057021f63
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3051, PR 1615, corte A1 de COPIA-APAGA-AO-ENVIAR), revalidação da volta 3

Rodada 4, só o delta: `forge-check parecer delta docs/reviews/v049-copia-apaga-ao-enviar.md`, intervalo `b7217afc..59165572` (volta 3: o A5 deste review e o A6 da segurança, sonda S5), `revalida: sim`. No domínio: `bin/forge-copia`, `tests/test_forge_copia_varrer.py` e as specs `tests/mutantes/v049-copia-apaga-ao-enviar-8.json` e `tests/mutantes/v049-copia-varrer-apagar-4.json`. Os pareceres de QA e de segurança e o bug do QA ficam fora do domínio. Revisão na cópia própria do brief.

- ci: 59165572f0365d159bf45a59e14bed4057021f63 verde
  (run 50693166300: suíte 10/10, mutação das 15 specs do diff, catraca, conferência e instalação verdes; só `bateria (pareceres)` e `bateria` vermelhas, as exceções do PARECER-LE-O-CI)

## Achados

## Sondas

## Parecer
Aprovado. O A5 fecha: a `sujeira` ganhou o `sombra` e o `--ignore-submodules=all` sai com `sombra or rede` (`bin/forge-copia:599`); o `conferida`, o único que passa a sombra, a liga (`:1096`); o `limpar` (`:673`, `:691`) segue sem ela, como antes. O teste novo `Entregues.test_gitlink_entre_ls_files_e_status_nao_roda_o_filtro` é a S5 da segurança com o gancho em `ler` (o gitlink entra logo depois do 1.º `ls-files --stage`); confere o ramo de falha pelo comportamento (o filtro não roda, a cópia fica), sem ler a fonte. O falso `grava` da classe `Apagar` ganhou o parâmetro novo, com o mesmo nome e a mesma posição (item 12).

**O `or rede` redundante.** Hoje ele não muda nada: o único chamador que passa `rede` é o `conferida`, sempre com `sombra=True`. Fica, e não é achado. Sondei a alternativa num commit local descartado (só `if sombra`, com as duas specs realinhadas): os testes de `Entregues` e de `Apagar` ficam verdes, mas `bin/forge-mutante --cobertura --base b7217afc` sai com rc=1 e `apagada · bin/forge-copia:598(base) · rede`; a isenção pede um trecho de 8 ou mais caracteres dentro do nó da condição, e o nó `rede` tem 4. No head, a mesma cobertura sai com rc=0. O texto do autor confere. O termo também protege um chamador futuro que passe `rede` sem `sombra`, e o comentário da linha diz que o `rede` só vem da sombra. Custa uma leitura a mais e nenhum risco.

**Mutantes.** A guarda nova (`:599`, o status da sombra não desce ao submódulo sem rede) está declarada em `tests/mutantes/v049-copia-apaga-ao-enviar-8.json`, e a antiga (a mesma linha com a condição falsa) foi realinhada em `tests/mutantes/v049-copia-varrer-apagar-4.json`. Rodei os dois aqui (`bin/forge-mutante --processos 1 --ids`): os dois morreram em `bin/forge-copia:599`, rc=0. A cobertura `--base b7217afc` dá rc=0, com a `:599` coberta pelos dois.

**Afrouxamento real além do declarado: não.** O delta só aperta (o status pela sombra deixa de descer ao submódulo também no `--entregues`). O afrouxamento real é o da rodada 1, pela ordem do dono de 18/12 14:00, com o título destacado. O rótulo `afrouxa-regra` segue fora do PR e quem o põe é o dono (`R-DECISAO`).

**Teto (H1):** `bin/forge-copia` tem 168+23 = 191 linhas contra `c59d4c9b` (`git diff --numstat`), igual ao declarado no PR (`teto: excedido, 191 linhas, ...`, com as 3 da S5). Aceito pelo mesmo motivo das rodadas anteriores.

Checklist do delta: `R-REVIEW`, `R-NEUTRO` e `R-CUSTO` sem violação; um commit de código em Conventional Commits, em português. PA-7: AR-12 (as duas specs realinhadas, mutação delas verde no CI do head); AR-1 e AR-2 (a cobertura acima); AR-4 e AR-5 (o teste novo roda pelo `no_processo`, sem rede). Testes rodados na cópia: o teste novo e `Apagar.test_s2_submodulo_depois_da_leitura_do_indice` (2 testes, OK).

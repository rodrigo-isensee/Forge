---
tipo: review
contrato: 1
pedido: release-0.50.6
branch: melhoria/release-0.50.6
commit: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: leva da 0.50.6 contra a main (v049 E1.3601)

Lido: `origin/main..52ec878d`, com a main em 7fd066e496bdd286dbb86c7c84f5de040c1b13d8. São 20 PRs novos para a main e o commit da marca. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Revalidação
Commit 888ca01e, PR 1698 (v049 E1.3631).
- Delta lido: `git diff --name-status 52ec878d 888ca01e`. Da marca até ele só mudaram os quatro pareceres `release-0.50.6.md` (`docs/reviews/`, `docs/qa/`, `docs/security/`, `docs/devops/`) e o `CHANGELOG.md`, em duas entradas da seção 0.50.6. Nenhum código, versão nem data. A main segue em 7fd066e4.
- Entrada da E1.3465, verdadeira. As duas entradas citadas são as `ENTRADAS` de `migrations/0.50.5/migrar:16`, e a migração só age com o sandbox ligado. O `forge-upgrade` só roda migração acima da versão gravada. Sonda: projeto na 0.50.5, com o sandbox ligado e sem as duas entradas. O upgrade sai 0, grava 0.50.6, não muda o settings e não cita o `denyWrite`.
- Entrada da E1.3494, verdadeira. `ESPERA_AUTOMATICA = False` em `bin/forge-copia:673`, e a única chamada de `para_espera` (linha 702, dentro do `instalar`) depende dela. Na main, que é a 0.50.5, o valor é o mesmo.
- O commit resolve o A1 e o A2 do parecer de QA. Os quatro achados abaixo não são tocados por ele e seguem abertos; o veredito e as tabelas não mudam.
- Rodada anterior (E1.3614): o `pedido:` passou de v049 para release-0.50.6, o que a promoção procura.

## Achados
- A1 (recomendado) bin/forge_sempre_atual.py:891 · Na abertura automática, a migração 0.50.5 que para perde o motivo: o registro corta em 160 caracteres e só pega o texto do doutor (sonda do forge-upgrade). Só passar `FORGE_SEM_DOUTOR` não basta: registre a partir de "a migração". O corpo do PR declara.
- A2 (recomendado) bin/forge-copia:673 · O comentário (e a ajuda, linha 39) diz que a espera automática fica desligada "até haver a limpeza das esperas", que chegou nesta leva. Quem lê conclui que já pode religar; faltam a corrida do #1685 e a promoção real fora do sandbox. Trocar a condição.
- A3 (recomendado) bin/forge-abrir-pr:10 · A ajuda diz que o passo 1 confere as "specs da branch"; desde o #1678 ele confere também as de fora do diff que mutam um arquivo tocado. O autor pode ser barrado por spec que não é dele sem a ajuda avisar.
- A4 (recomendado) bin/forge-fechar:919 · A regra do que pode sumir com a cópia ficou em dois lugares: aqui o clone sai com `.forge/run/` e parecer já enviado; no `sujeira` do forge-copia, a worktree com os mesmos arquivos fica. Falha para o lado seguro, mas prende disco. Uma regra só, no forge-copia.

## Parecer
Aprovado. Não achei defeito que impeça a promoção nem regra da fábrica afrouxada. Os quatro achados são de mensagem, comentário e duplicação.

### Marca (lida por inteiro)
- Contra a develop em ae2c6acb8d6c1dfaa068ebbed30aa18154102837, muda só o `CHANGELOG.md`, as duas `plugin.json` (0.50.5 para 0.50.6) e os 20 fragmentos apagados. Nenhuma linha de código.
- Na marca, as 20 entradas da seção 0.50.6 são iguais às dos 20 fragmentos, e o resto do `CHANGELOG.md` não mudou (comparado por script).
- Contagens do corpo do PR 1697 que conferem: 22 merges desde a marca da 0.50.5, 20 PRs novos para a main, 525 linhas no `teto:` (447 e 78), três PRs com o rótulo `afrouxa-regra`.

### Conjunto (diff de `bin/`, `scripts/`, `migrations/` e `.github/` lido por inteiro)
- `release.yml` (#1684): executei o passo do job `testes` com as 192 combinações de entrada. Só passam a prova da árvore com partes e teto pulados, e partes e teto em success sem a prova. O workflow novo ainda não rodou no GitHub; a primeira execução será a desta versão.
- Migração 0.50.5 (#1683): sonda em projeto temporário na 0.50.4, com chave repetida no settings. O `forge-upgrade` sai 1 e a versão segue 0.50.4. A mesma sonda, com o corte de 160 caracteres aplicado à saída, dá o A1; a abertura automática não foi rodada.
- `deps --selar` (#1669, #1679, #1685): a recusada pelo conteúdo, a repetida e a vencida saem pelo descritor, sem seguir link. Erro de sistema e nome fora do padrão não apagam na hora; o nome fora do padrão nunca. A espera automática segue desligada.
- `forge-fechar` (#1682, #1696): o clone com ignorado que se perderia fica; status com erro também o segura.

### Leitura antecipada
Conferi os achados dela nas linhas: R1 a R4 seguem abertos e são os A1 a A4. O R5 (o mesmo vazamento de `GIT_*` fechado de duas formas nos testes) é só duplicação em teste e não virou achado. O C1, sobre o corpo, está resolvido: o #1695 e os seis testes de valor trocado entraram.

## Regras afrouxadas da versão
- afrouxamento real: não

Tabela refeita pelo diff e pela `tests/catraca.py --modo regras --base origin/main`, que sai 1 com três itens: `release.yml`, `bin/forge-check` e o teste do #1692. Por isso o PR para a main precisa do rótulo do dono, aplicado depois do último push.

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1675 | `bin/forge-check` (arquivo de etapas) | sim | não | só divide o arquivo de etapas fechadas; falha ao gravar não tira nada do pedido; nenhum portão muda |
| #1679 | `bin/forge-copia` e `tests/test_forge_copia_deps.py` | sim | não | mesmas recusas; muda o que se apaga, e os testes separam a que sai da que fica |
| #1684 | `.github/workflows/release.yml` | sim | não | mesma suíte, em 10 partes; o teto de pulados, que já valia, passa a ser da soma; o `release` exige o job `testes` em success |
| #1692 | `tests/test_forge_mutante_teto.py` | não | não | a asserção trocada proíbe `CPU` ou `load1`, que inclui o caso antigo; medida, teto e veredito iguais |
| #1669, #1685 | `bin/forge-copia` | não | não | âncora por projeto e prazo para apagar; nenhuma espera passa a ser promovida sem conferência |
| #1678 | `bin/forge-mutante` | não | não | aperta: confere também a spec de fora do diff; dois testes trocaram o cenário para isso |
| #1680, #1681, #1682, #1683, #1694, #1696 | `forge-testes`, `forge-init`, `forge-fechar`, migração, `forge-changelog` | não | não | apertam uma recusa ou guarda |
| #1687 | `scripts/suite-paralela.py` | não | não | tira `GITHUB_BASE_REF` só dos processos de teste; a catraca do CI não passa por ele |
| #1688, #1690 | `forge-status`, `forge-upgrade` | não | não | só texto de saída, com filtro de controle |
| #1686, #1691, #1693, #1695 | só testes | não | não | tiram dependência do ambiente; a opção proibida do brief segue reprovando, com teste próprio |

A tabela do corpo do PR 1697 bate com o diff nas quatro linhas dela, inclusive o #1692, sem rótulo.

### Testes com valor esperado trocado
Os seis que a catraca pede para conferir, além do teste do #1692. Nenhum afrouxa.

| Teste | O que mudou |
|---|---|
| `test_migracao_0_50_5.py` · `test_ilegivel_ou_com_tipo_errado_avisa_e_nao_altera` | de saída 0 para 1, com motivo e o que fazer no stderr; arquivo intacto |
| `test_migracao_0_50_5.py` · `test_settings_que_nao_e_arquivo_comum_avisa_sem_travar` | de saída 0 para 1; segue sem travar nem alterar |
| `test_migracao_0_50_5.py` · `test_pasta_sem_permissao_de_leitura_avisa_e_nao_altera` | de saída 0 para 1; exige também o "rode de novo" |
| `test_ci_local.py` · `test_rapida_e_bateria_rodam_a_suite_pelo_script_dividido` | exige a suíte por partes no `release.yml`; segue proibindo `unittest discover` |
| `test_forge.py` · `test_release_com_permissao_por_job` | cinco jobs no lugar de dois; só o `release` escreve, e `testes` fica sem permissão |
| `test_suite_partes.py` · `test_partes_pulam_a_suite_so_com_a_arvore_provada` | a condição passou do passo para os jobs `partes` e `pulados`; o token segue só na árvore e na publicação |

### Testes e CI
- ci: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a verde
  Run 51486359501: suíte 10/10, instalação, mutação das specs do diff, passos e verificações longas em pass; catraca em pass (run 51486359460). Só `bateria (pareceres)` e `bateria` falham, à espera dos pareceres. Na marca 52ec878d o CI também foi verde (run 51472807987). Os dois são contra a develop. A suíte e a mutação não foram rodadas à mão; na marca, `tests/test_pesos_teto.py` passou (2 testes).

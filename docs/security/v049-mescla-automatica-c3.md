---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 8f759d1d8c85a6f77a6776693370bbeb564b4ad7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c3 (E1.2774, PR 1586, revalidação da volta 4)

Delta lido (`forge-check parecer delta`): `3bece30f..8f759d1d`; no domínio, `bin/forge-fechar` (`parecer_aprovado_puro` escolhe pelo `validar_documento` do forge-check e chama o `pareceres_divergentes` dele) e `tests/test_fechar_automatico.py` (dois testes). As rodadas anteriores ficam no git.

Afrouxamento real: não. Frente à develop, o `--disparo` só ganha paradas no 3c; sem a opção nada muda.

Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

Estado da rodada anterior: A5 resolvido. `bin/forge-fechar:2647` pula o que o `validar_documento` devolve como `None` (sem frontmatter, `contrato: 0`), a mesma escolha de `bin/forge-check:2375-2376`; a S4 agora para com rc=1 e sem merge em `docs/qa/` (aceite e bug médio) e em `docs/security/` (riscos-aceitos). S1 a S3 reaplicadas no head: as três param com rc=1, sem merge.

Conferido sem achado no delta: o `pareceres_divergentes` recebe as tuplas com os campos no índice 2, só da branch e do pedido do vigente, como o pr (`bin/forge-check:2391`); a linha `divergente` só acrescenta parada (`bin/forge-fechar:2685-2686`), e a quebra de linha num nome não forja `campo` útil (o caminho passa pelo `caminho_impresso` e a linha `divergente` já para). Um `contrato: 2` mais novo continua candidato, como no pr, e o `pareceres_divergentes` para (riscos-aceitos contra aprovado). Um aprovado forjado com o mesmo `parecer`, `revisor` e `commit` do vigente com aceite vence aqui e no pr (mesma escolha); a defesa é a autoria do papel no pr (`autoria_do_parecer`), lida pelos status `parecer-*` do passo 1, fora do delta. Os erros de `ler_frontmatter` (chave repetida) seguem lidos para o escolhido.

Mutante: sem spec nova em `tests/mutantes/` para as duas guardas, e isso não reprova. Mutei à mão as duas guardas: voltar o `validar_documento` para o `ler_frontmatter` em `bin/forge-fechar:2647`, trocar o `if` da divergência em `:2666` por falso e tirar o `die` de `:2686`. Os três mutantes caem nos dois testes novos, e a cópia voltou limpa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `8f759d1d`: suíte (10 partes), bateria, catraca, instalação e mutação das duas specs concluídas e verdes; falta só `bateria (espera parecer)`, que espera os pareceres. Rodado localmente: as sondas S1 a S4 e três sondas extras (contrato 2, divergente em `docs/security/`, mesmo commit sem aceite), além dos dois testes novos sob os mutantes. Varredura de segredos e de workflow ausentes do PATH (lacuna; o delta não toca workflow nem segredo).

---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-contribuicao-env-renomeado
commit: ed5113b48015894ac6b9403b8eab8cae0d9760f1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, conferência da contribuição e o arquivo .env (E900.1042, PR 1997)

## Parecer
**Aprovado.** A lista de nomes de `scripts/verificar-contribuicao.sh` passa a trazer todo estado do diff menos o apagado, com o nome como está no disco. É um comportamento só, com 6 linhas somadas e 5 tiradas no script. Sem achados.

afrouxamento real: não. A única recusa que deixa de existir é a do modelo (`.env.example`, `.env.sample`, `.env.template`) em pasta cujo nome o git cita. Era engano: a aspa final da citação entrava no nome e ele deixava de casar com a lista de modelos. O mesmo modelo em pasta comum já passava, e o conteúdo dele segue varrido.

- ci: ed5113b48015894ac6b9403b8eab8cae0d9760f1 verde

Run 52710604530: as 10 partes da suíte, a instalação, as verificações longas e a mutação da spec do diff verdes; catraca verde no run 52710604506.

### A leitura e o filtro
- **Estados:** `--diff-filter=d` tira só o apagado; novo, mudado, renomeado, copiado e de tipo trocado ficam. No renomeado e no copiado, `--name-only` traz o nome novo.
- **Separação por NUL:** com `-z` o git não cita o nome, e por isso o `core.quotepath` saiu da linha sem perda.
- **Shell:** `read -d ''`, `${arq##*/}`, `${arq//[[:cntrl:]]/?}` e as classes do `case` não pedem opção do shell nem versão nova do bash. Executado só no bash 5.3 e git 2.53, nas localidades C e C.UTF-8; outra versão, só por leitura.

### Os consumidores
- O CI chama o script e lê só o código de saída; o `scripts/ci-local` executa o mesmo passo do workflow, também pelo código. O pre-push lê o código e reimprime a saída sem caractere de controle. Nenhum deles interpreta o texto da linha.
- No caso honesto, a saída e o código 0 são os mesmos da base. Com achado, segue o código 1; sem base comum, o erro do git (128) é igual nos dois.
- O repositório não versiona nenhum arquivo que a lista nova passe a recusar.

### O que foi conferido
- `tests/test_contribuicao_env_renomeado.py` no head: 9 testes verdes aqui.
- Script da base contra o do head em repositório descartável: modelo em pasta com aspas, quebra de linha e contrabarra (recusado na base, passa no head); o mesmo modelo com um segredo no conteúdo (recusado nos dois); nome com quebra de linha ou byte fora do UTF-8 no sufixo (recusado nos dois); renomeado sem mudança (passava na base, recusado no head).
- Cada linha mudada do script tem guarda declarada na spec de mutação, com teste do ramo de falha.
- Regras de leitura do `docs/engineering/praticas.md`: nomes, duplicação e regras com ID sem ressalva. A segurança tem parecer próprio.

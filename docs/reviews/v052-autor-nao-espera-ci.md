---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-autor-nao-espera-ci
commit: b0c3f0323c3d9d64126ee259cba4cec7668aa675
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o autor entrega sem esperar o CI (E900.1251 e E900.1263, PR 2028)

## Achados
- A1 (recomendado) bin/forge-check:12319 · o `entrega` sai com rc 1 por qualquer reprovação (escopo, árvore suja, check já vermelho), e a frase manda relatar `pendente: CI em curso` sem dizer que vale só se o CI pendente for a única falta; visto na leitura, e a conferência repete a prova

## Parecer
**Aprovado.** O brief de código e o de volta deixam o autor entregar com o CI em curso. A conferência da entrega e o merge continuam exigindo o CI verde. Um achado recomendado, que não devolve.

afrouxamento real: sim. O autor deixa de provar o CI verde antes de entregar. A decisão do dono de 30/12 15:24, item 2, autoriza. Nenhum portão muda: a conferência e o merge reprovam CI pendente ou vermelho como antes.

- suíte: b0c3f0323c3d9d64126ee259cba4cec7668aa675 rc=0 módulos=test_brief_prova_possivel,test_forge.TmpdirComRecuo
- ci: b0c3f0323c3d9d64126ee259cba4cec7668aa675 verde

### Revalidação (E900.1263)
Delta lido: `8443b479d2476d6f1cb739f8795cf9f1da75fd3c..b0c3f0323c3d9d64126ee259cba4cec7668aa675`, um commit, só `test_sonda_s1_tmpdir_em_prosa` em `tests/test_forge.py`. O resto do parecer vale do sha anterior.

- **Mesmo caso:** a sonda insere a mesma frase com `$TMPDIR` logo depois da linha do cache do `gh` e ainda exige exatamente 1 ocorrência apontada.
- **Nada enfraquecido:** a linha é achada pelo prefixo, não pelo número, e o teste exige que ela exista uma única vez; se sumir ou se repetir, reprova.
- **Afrouxamento no delta:** não. O "sim" acima é o do PR inteiro e não mudou.

### A pendência serve só ao autor?
Sim. No `bin/forge-check` o diff muda só texto impresso: a constante `PENDENTE_DO_CI` e as duas linhas de prova que a usam.

- **Conferência da entrega:** `prova_do_ci` não muda e reprova check pendente, vermelho, ausente ou não lido.
- **Merge:** `checks_do_head` e `checks_ruins` não mudam.
- **Leitura das provas:** `conferir_provas` usa o primeiro comando entre crases da linha, e o sufixo vem depois dele. A leitura do brief não muda.
- **Alcance:** fora do Forge e nos briefs de parecer, o texto não aparece.

O teste novo roda as duas funções com o mesmo check em `pending` e em `pass`: com `pending` as duas reprovam, com `pass` as duas aceitam.

### Os dois cortes da skill `esperar-estado` tiraram regra que ainda vale?
Não. Cada frase retirada continua escrita em outro ponto, e o laço, que é o que se executa, não mudou.

| Frase retirada | Onde continua |
|---|---|
| Regra 1: o PR fica `MERGED` ou `CLOSED`; o envio grava `rc=` | descrição da skill, tabela de saídas e seção do envio longo |
| Regra 3: falha com check pendente não encerra | `envio-longo.md`, "O código 8": 8 com check pendente, 1 com falha e nada pendente |
| Regra 3: o que espera parecer ou rótulo não segura | mesma seção (código 3) e a linha `fim=checks:0` ou `3` da tabela |
| Regra 3: PR sem checks é pendente; 4 voltas dão `fim=sem-ci` | mesma seção e a linha `fim=sem-ci` da tabela |

A regra 3 agora aponta para o `envio-longo.md`. O invariante da skill em `tests/config.json` (a trava por `kill -0`) segue no texto.

### O que foi conferido
- `tests.test_brief_prova_possivel` e `tests.test_forge.TmpdirComRecuo` no head: 17 testes verdes aqui.
- A mutação da spec do diff (3 mutantes) passou no CI; não rodou aqui.
- O PR traz a medida, o critério de reversão e o risco de a sessão principal não acompanhar.

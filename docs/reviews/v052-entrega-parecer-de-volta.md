---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-parecer-de-volta
commit: d9b21280a0564bc37d4245949086ee79a3776a32
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, o selo recusa o parecer de outra branch (E900.1584, PR 2069)

## Achados
- A1 (recomendado) bin/forge_parecer_de_volta.py:39 · O review que só sobrescreve o parecer de outra branch é recusado até o Entregar dizer `branch: <a dele>`, e a mensagem afirma que a entrega o recusa, o que nesse caso não ocorre. A correção indicada resolve. Sugestão: pôr a condição no texto, junto do PR 2.
- A2 (recomendado) bin/forge_parecer_de_volta.py:37 · A busca da entrega conferida roda também sem parecer de outra branch na lista: 9 a 12 processos do git por brief de portão nas medidas. Sair antes quando `alheios` está vazio dá o mesmo resultado. Sem efeito visível no tempo do selo.

## Parecer
Aprovado, com dois recomendados. O selo ganha uma recusa, não perde nenhuma, e a conferência da entrega não muda.

afrouxamento real: não. O diff só soma linhas de reprovação ao resultado do `forge-check brief`; nenhuma condição antiga foi tirada ou trocada, e a entrega segue como barreira do que a regra nova não vê (pasta inteira, glob, caminho fora da forma do git).

- ci: d9b21280a0564bc37d4245949086ee79a3776a32 verde

### O que foi conferido
- **Brief legítimo:** dos 8587 briefs de portão guardados, 38 declaram parecer com nome diferente do da branch. Julguei esses 38 no commit revisado e no histórico da hora do selo: 30 aceitos, 6 recusados e 2 sem commit legível. Limites: a base usada foi o Base-sha do brief, e os outros 8549 não foram julgados um a um.
- **Os 6 recusados são acertos:** quatro são os da release que o PR cita. Os outros dois são de uma branch só de pareceres, e o parecer de review dela precisou de um segundo commit para trocar o `branch:`, a mesma correção que a mensagem pede.
- **Recusas antigas:** a saída do `forge-check brief` na base e no head foi comparada em 14 briefs recentes do v052 (4 aprovados, 10 reprovados). Mesmo código de saída em todos; a única diferença é o caminho da cópia na linha `destino:`.
- **Tempo:** mediana de 2,1 s na base e 1,8 s no head, com a máquina em uso: a diferença é ruído. A regra sozinha leva de 0,11 a 0,38 s.
- **Mensagem:** diz o arquivo, a branch dele, a branch do brief e as duas saídas. Aceita a forma com crase, aspas, parênteses e ponto final; `Branch:` com maiúscula e `**branch:**` não contam, e a mensagem mostra a forma certa.
- **Reuso:** o que é parecer vem do `e_parecer`; a leitura do frontmatter, da conferida e da base vem das funções do `forge-check` que a entrega usa. O `na_raiz` não sobra: o `e_parecer` aceita subpasta, e a entrega não.
- **Tupla `NOMES`:** nome que suma do `forge-check` quebra o teste do módulo ao carregar, e os testes do selo de verdade também. O acoplamento fica visível numa linha só.
- **Sem repositório lido:** a regra se cala, e o selo reprova pelo motivo dele; há teste.
- **Dois testes fora da lista:** só acrescentam à cópia parcial do `bin/` o módulo novo e, num deles, o `forge_pareceres.py` que ele importa. Nenhuma asserção mudou. `tests.test_conferente_estavel` e a classe `EscritaDoDestino` passam (18 testes).
- **Teste novo:** 26 testes passam.
- **Mutação:** os dois checks das specs do diff passaram no CI deste head; `--cobertura` não aponta condição sem mutante e `--conferir` acha todos os trechos. Não rodei mutante aqui.
- **Develop em 987e0162:** a junção não tem conflito, e os PRs 2063 e 2068 mexem em `bin/forge-testes` e `bin/forge-fechar`, que este diff não toca nem chama.
- **Tamanho e commits:** 74 linhas acrescentadas em `bin/`, um comportamento, mensagens claras, fragmento e índice presentes. O PR traz critério de reversão e o motivo de o existente não bastar.

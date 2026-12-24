---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 0a20ad882d541d11ae83aec133be30653bfb0ff9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3628, volta 4)

**Aprovado, com uma recomendação a corrigir antes do merge.** O A6 está fechado: em ISO-8859-1, a isca não roda em nenhuma das três leituras (S1), e o nome do gancho sai com os bytes certos (S2). Em poucas codificações multibyte, alguns nomes ainda não voltam ao git com os mesmos bytes (A7). Nada executou ali.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados
- A7 (recomendado) bin/forge_pareceres.py:409 · Em poucas codificações multibyte do sistema, alguns nomes não voltam ao git com os mesmos bytes depois de decodificados. Monte o argumento direto em bytes, sem decodificar

## Sondas

## Detalhe dos achados
**A7** · severidade baixa · esforço P · dono: `tech-lead` (autor).
- **Origem:** a correção que o parecer anterior pediu para o A6 dizia valer "em qualquer locale". Isso estava errado, e o erro é da segurança, não do autor.
- **Provado:** em 2 locales multibyte, criados numa pasta temporária, o nome saiu trocado. A isca não rodou em nenhuma das três leituras.
- **Por que não bloqueia:** ao contrário do A6, não consegui execução, e o processo precisaria estar num locale raro, que a estação e o CI não usam. Não marco como não explorável porque uma parte não pôde ser testada com o git daqui (2.53.0).
- **Correção mínima:** na linha 409, separe a saída em bytes e monte a opção em bytes, sem decodificar. Numa cópia descartável, isso acertou o nome em todos os locales sondados. Três verificações, em `test_nome_com_byte_fora_do_utf8` e `test_programas_zerados_pelo_nome`, tratam o argumento como texto e precisam de ajuste; o resto de `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` passou.
- O detalhe da sonda está guardado fora do repositório, com o Jarvis.

## Revalidação
Delta lido: `749a3d4ec..0a20ad882`, no domínio só `bin/forge_pareceres.py` (2 linhas).

| Ponto | Estado |
|---|---|
| A6, S1: a isca nas três leituras, em ISO-8859-1 | Fechado: não roda; com o código anterior, o mesmo teste a vê rodar nas três |
| A6, S2: o nome do gancho, em ISO-8859-1 | Fechado: sai com os bytes `c3 a9`; com o código anterior, o teste falha |
| A3, chaves `http.*` da cópia | Segue aberto, fora deste PR: ideia GIT-LIDO-HTTP-DA-COPIA-LEVA-CREDENCIAL |
| A4, `branch` iniciada por traço | Segue aberto, fora deste PR: ideia PARECER-BRANCH-COM-TRACO |

- **Outras codificações:** conferi a ida e volta dos nomes, com um e dois bytes variáveis, em 23 codificações. Em 19 os bytes voltam iguais, entre elas UTF-8 e todas as de um byte conferidas; as outras 4 são o A7.
- **Testes do autor:** os dois novos criam o próprio locale, não são pulados e falham sem o conserto.

**Afrouxamento real: não.** O delta só muda como o nome é lido; nenhuma chave deixou de ser procurada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: suíte (10 partes) e mutação das quatro specs verdes, com o mutante que volta ao UTF-8 fixo barrado; faltam só `bateria` e `catraca`, que esperam parecer e rótulo. As sondas usaram repositório e HOME temporários, servidor local e isca que só cria um arquivo. A execução por gancho da config não foi testada aqui, porque o git 2.53.0 não conhece essa chave. Sem varredura de segredo nesta volta.
- ci: 0a20ad882d541d11ae83aec133be30653bfb0ff9 verde

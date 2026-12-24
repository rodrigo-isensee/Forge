---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3646, volta 5)

**Aprovado, sem achado novo.** O A7 está fechado, em Big5 inclusive: o nome lido da config volta ao git com os mesmos bytes. O A6 segue fechado: a isca não rodou em nenhuma leitura.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados

## Sondas

## Revalidação
Delta lido: `0a20ad882..5ef35c1fd`, no domínio só `bin/forge_pareceres.py` (2 linhas, 408 e 409).

| Ponto | Estado |
|---|---|
| A7, nome trocado em poucas codificações multibyte | Fechado: a linha 408 monta a opção em bytes, sem decodificar, como pedido |
| A6, isca nas três leituras fora do UTF-8 | Segue fechado: não rodou |
| A3, chaves `http.*` da cópia | Segue aberto, fora deste PR: ideia GIT-LIDO-HTTP-DA-COPIA-LEVA-CREDENCIAL |
| A4, `branch` iniciada por traço | Segue aberto, fora deste PR: ideia PARECER-BRANCH-COM-TRACO |

- **A7, sonda própria:** em 16 codificações, com apelido, gancho e filtro no mesmo nome (também com `=` e com espaço), os bytes saíram iguais em todas. Com o código da volta 4, a mesma sonda falha em 4: Big5, Big5-HKSCS, Windows-31J e Johab.
- **A6, sonda própria:** 108 leituras em 7 codificações, todas chegaram ao servidor de teste e nenhuma rodou a isca. Com o código anterior ao conserto do A6, a mesma sonda a vê rodar em 9.
- **Testes do autor:** `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` passam aqui (40 testes). O teste novo em Big5 cobre as três leituras, e o mutante que volta a decodificar o nome é barrado no CI. As verificações alteradas comparam agora em bytes e seguem exigindo os mesmos nomes e valores.

**Afrouxamento real: não.** O delta só muda como o nome é passado adiante; a lista de chaves procuradas e os valores que as zeram são os mesmos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: suíte (10 partes) e mutação das quatro specs verdes; faltam só `bateria` e `catraca`, que esperam parecer e rótulo. As sondas usaram repositório e HOME temporários, servidor local e isca que só cria um arquivo.

Limites: a execução por gancho da config não foi testada, porque o git 2.53.0 não conhece essa chave; foi conferido só que o nome sai certo. Pelo mesmo motivo, a forma nova do apelido não roda aqui em nenhuma versão do código. Sem varredura de segredo: o `gitleaks` não está no PATH.
- ci: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55 verde

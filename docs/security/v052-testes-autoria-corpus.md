---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-autoria-corpus
commit: ba3f936309fa101d8dc64988689a3fd631afc3b8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.666 (PR 1939)

Aprovado, sem achados. Os dois testes caem quando a ferramenta erra, e cada caso de autoria responde só pelo próprio envio. O PR só muda testes e o fragmento do changelog.

Gatilhos: nenhum da lista tocado; o diff mexe em teste de controle (classe C).

- ci: ba3f936309fa101d8dc64988689a3fd631afc3b8 verde

## Achados

## Sondas

## Respostas às perguntas
1. **As recusas de autoria seguem cobertas?** Sim. Os nove casos continuam na lista, com o piso de nove conferido, e cada um ainda exige o código 1, a mensagem de autoria e nenhum envio. A contagem de partida é lida antes da chamada do `publicar` (`tests/test_autoria_clone.py:714`), então o envio indevido do próprio caso entra na comparação (`:724`).
2. **O teste do corpus prova a ferramenta?** Agora, sim. Ele roda o `forge-fechar` sobre os PRs gravados: recusa, sem merge, quando o PR fechado tem o sha da branch, e mescla uma vez quando os sha são outros. As asserções que saíram comparavam literais com eles mesmos.
3. **O `gh` falso ficou mais permissivo?** Não. O método `gh_falso` passou a derrubar o teste se o falso recusar a forma da chamada; antes, o erro virava texto vazio.
4. **Há dado real nas respostas gravadas?** Nenhuma chave, credencial, dado pessoal ou nome de projeto. Ficam número, estado, base e sha de PRs deste repositório, que é público, e o nome de uma branch dele. Esses dados já estavam no teste, e o nome da conta saiu dele.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma ferramenta, regra ou lista protegida mudou, nenhum caso de recusa saiu, e o teste do corpus passou a detectar erros que antes não via.

## Provas
Mudanças de propósito na ferramenta, uma por vez, em clone descartável, rodando só o teste afetado:

| Mudança | Teste do PR | Teste da base |
|---|---|---|
| nenhuma (controle) | os dois passam | não rodado |
| `forge-check` recusa com o código certo, mas faz um envio só no primeiro caso | cai 1 caso | caem 9 casos |
| `forge-fechar` ignora o PR fechado do mesmo sha | cai | passa |
| `forge-fechar` não compara o sha do PR | cai | não rodado |

- Os dois módulos do item na cópia de revisão: 72 testes, `OK`.
- Suíte e mutação: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O varredor de segredos não está instalado no ambiente: a conferência de dados foi feita por leitura do diff inteiro. Suíte e mutação só no CI.

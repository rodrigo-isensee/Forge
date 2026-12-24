---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: ef20a7dbcecf4fe1d72cfc675a7aa87a40cc606a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, forge-fechar confere a cópia (PR 1721), revalidação do A4

Aprovado. O A4 fechou: a recusa de rede e o resultado da conferência da config da cópia têm mutante, e os jobs de mutação das specs do diff passaram no commit revisado. Não há item bloqueante novo.

Afrouxamento real: não. O delta só acrescenta mutantes em `tests/mutantes/`; `bin/forge-fechar` e os testes são os mesmos do `955915b6b`, e nenhum portão, check ou parecer muda.

- ci: ef20a7dbcecf4fe1d72cfc675a7aa87a40cc606a verde

## Achados
- A1 (recomendado) bin/forge-fechar:650 · segue como no parecer de 955915b6b (conferência no modo --dry-run).
- A2 (recomendado) bin/forge-fechar:195 · segue como no parecer de 955915b6b (mensagem e alcance da recusa da pasta de ganchos).
- A3 (recomendado) bin/forge-fechar:212 · segue como no parecer de 955915b6b (comando de correção da recusa de rede).
- A5 (recomendado) bin/forge-fechar:165 · sem mutante próprio: esta linha e as 188, 233, 239, 240 e 246 (padrão ou guarda anterior reescrita). Declarar em tests/mutantes/; a 240 (log.showSignature) também sem asserção em teste.

## Por que o A5 não bloqueia
Está fora do delta (`bin/forge-fechar` não mudou), e pela leitura dos testes as linhas 165 e 188 são exercidas por casos do módulo e por mutantes das linhas vizinhas. As 233, 239, 240 e 246 são guardas que já existiam, reescritas pelo PR: a 233 e a 239 têm asserção no módulo, e a 246 é o alvo de um mutante de spec anterior (`v048-fechar-git-neutro-3.json`), que o CI deste PR não roda.

## Critério → teste → resultado
Só o delta; o resto vale dos pareceres anteriores.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A recusa de rede tem prova de mutação | `tests/mutantes/v049-fechar-git-neutro-7.json`, linha 211 | chave de rede definida pela cópia | passou no CI |
| O resultado da conferência da config tem prova de mutação | mesma spec, linha 176 | chave achada na config da cópia | passou no CI |
| Demais guardas em shell do delta têm mutante | specs `-8.json` e `-9.json` | modo de teste, pasta de ganchos, destino ilegível | passou no CI |
| Cópia comum, worktree e pasta de ganchos configurada seguem ou recusam como o texto diz | `tests.test_fechar_git_neutro` e as sondas do parecer anterior | pasta do projeto, do usuário e da cópia | passou: segue ou recusa como descrito (código sem mudança) |

## Cenários e resultado real
- CI no `ef20a7dbc` (check-runs do commit): suíte em 10 partes, teto de pulados, instalação, catraca e os 9 jobs `mutação (specs do diff)` com `success`; só `bateria` e `bateria (pareceres)` esperavam os pareceres. No head `a0ce3293a` (mais o parecer de review), o `gh pr checks 1721` tinha pendente só `bateria (espera parecer)`.
- Cada job de mutação roda `forge-mutante <spec> --base <topo da develop>`; como `bin/forge-fechar` está no diff, os mutantes dele rodam, e sobrevivente reprovaria o job. A prova é a conclusão do job, não a saída dele (o log não foi baixado).
- Cruzamento local das linhas acrescentadas em `bin/forge-fechar` com o trecho de cada mutante das specs do pedido: todo trecho ocorre uma vez no arquivo; o que sobrou de decisão está no A5. A linha 215, sem mutante, é equivalente, como o review confirmou.
- `bin/forge-mutante --cobertura --base 66bf0d274`: nenhuma condição sem mutante; 3 linhas `texto sem mutante` (226, 281 e 283), que são declaração de variáveis e a chamada do git, sem decisão de guarda nova.
- Local: `python3 -m unittest tests.test_fechar_git_neutro`, 46 testes, OK, em 65 s. Sem teste novo no delta, não há vermelho a repetir; o do parecer anterior segue valendo.
- `forge-check docs --base develop`: ok. Mutação local não rodada: fica no CI.

## Acessibilidade
Não se aplica: ferramenta de linha de comando; a saída é texto puro.

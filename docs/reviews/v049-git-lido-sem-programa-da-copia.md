---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3605, volta 3)

## Achados
- A5 (recomendado) bin/forge_pareceres.py:434 · segue aberto: o motivo do `fetch` se perde, e a Recusa diz só que o commit falta depois dele. O corpo do PR o deixa para fatia própria
- A8 (recomendado) bin/forge_pareceres.py:404 · num locale fora do UTF-8 (Latin-1), o nome não ASCII é lido em UTF-8 e passado em Latin-1: `hook.café.event` não é zerado, e um nome com travessão sobe `UnicodeEncodeError`. Leia a saída em bytes e use `os.fsdecode`

## Parecer
**Aprovado.** O A6 e o A7 estão fechados. O `git_lido` lê do próprio git os nomes `alias.*` da cópia e zera cada um com `!false`, sem deduzir o nome pelo valor do ajudante.

**Por que o A8 não bloqueia.** Ficou provado que o nome escapa, não que algo executa. A execução pediria git 2.54 ou mais novo e o usuário num locale que não é UTF-8; o git daqui é o 2.53.0, que não roda gancho da config. Em C e em UTF-8 o nome sai certo.

**Afrouxamento real: não.** O delta só acrescenta restrição: nenhuma guarda saiu, `tests/config.json` não mudou, e as asserções dos testes alterados são as mesmas, agora também com a segunda camada sozinha.

## Revalidação
Delta lido, pelo `forge-check parecer delta`: `d327d4309e61f874cca6ad1d486e01194794d29c..749a3d4ec8c83d944d8a6377935e91e6aa77fd6c`.

| Pergunta do pedido | Resposta |
|---|---|
| Todo `alias.*` da cópia sai zerado, qualquer que seja o ajudante? | Sim, com a ressalva do A8 para nome não ASCII. As sondas S1 a S3 da volta 2 não executam mais |
| O ajudante instalado, o `store` e a forma com `!` seguem? | Sim: `test_ajudante_do_usuario_segue` confere que a senha de cada um chega ao servidor, com o apelido na cópia |
| O fragmento diz só o que foi provado? (A7) | Sim. Apelido e gancho têm teste e mutante; o gancho só executa do git 2.54 em diante, e o CI roda o 2.56.1 |
| O corpo do PR diz só o que foi provado? | Sim no que conferi: 34 testes na classe, 16 mutantes em cada uma das duas specs e 1 na terceira, 41 linhas a mais e 8 a menos. A varredura de 1.024 chaves não foi refeita |

- **Leitura dos nomes:** código acima de 1 devolve `(128, "")`, conferido com uma config quebrada. Com 12.000 apelidos longos, que não cabem na linha de comando, a leitura também recusa com `(128, "")`.
- **Redundância mantida:** o laço da `config_repassada` fica como segunda camada, com testes e mutantes próprios. Aceito.
- **A1 a A4:** seguem resolvidos.

### O que foi conferido
- Classes `GitLidoSemProgramaDaCopia` e `ListaFechada`: 53 testes verdes, com o git 2.53.0.
- Sondas próprias pelo `git_lido` do head, com servidor que responde 401, no `ls-remote`, no `fetch` e na `lista_fechada`. Usaram oito formas de ajudante, entre elas `manager.exe`, `ausente;`, `!git credential-ausente`, `$X` e `$(echo ausente)`. A isca não rodou em nenhuma, e as leituras chegaram ao servidor.
- Controle: sem a primeira camada, as três primeiras formas executam a isca nas três leituras.
- O apelido vindo de `include.path` e de `config.worktree`, com maiúsculas no nome, também não rodou.
- Nomes com `=`, com espaço, vazios ou sem valor são zerados e não derrubam a leitura.
- CI do head (run 51473455822): suíte (10 partes) e instalação verdes. No log da mutação, os 33 mutantes das três specs morreram, com o git 2.56.1.

### O que não foi conferido
- O gancho da config não foi executado aqui, porque o git local é o 2.53.0; a prova é o teste e o mutante no CI.
- A varredura de chaves da volta 3 é relato do autor.
- O `catraca` não pesou no veredito. O vermelho é da rodada 51473455836, que cedeu a uma mais nova; nesta (51473558231), a conferência está verde e falta o rótulo do dono.

- ci: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c verde

---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-cache-invalido
commit: bfd7d9273d463044109eddf3c2406e2e3ac84a6b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1670, cache inválido na VD-3)

Etapa E1.3432. Lido: `c304887d..bfd7d927`, em `bin/forge-check` e nos testes.

**Afrouxamento real: não.** Este head não perdeu nenhum bloqueio da 0.50.4 nem da develop em nenhuma das sondas abaixo. O A4 do parecer da release-0.50.5 está fechado no código; falta levá-lo à branch da release.

## Gatilhos
Gatilhos: controles do Forge (guarda de versão VD-3).

## Achados

## Sondas
- S1 · forge-check pr v1 --raiz P/app; atraso provado em P; P/app é repositório git sem marcador, com cache de `ultima` "0.0." e 5000 noves · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; na develop, aviso
- S2 · o mesmo de S1 no clone P/.forge/wt/x, sem marcador nele · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; na develop, aviso
- S3 · forge-check pr v1 na worktree com marcador e atraso provado nela; o cache enorme é o do projeto · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; na develop, aviso
- S4 · o mesmo de S1, com o cache de P/app igual a 200000 colchetes abertos · espera: "a conferência não vale" (0.50.4) · obtido: "a conferência não vale"; na develop, erro interno de recursão

## Diferencial com a 0.50.4
Grade refeita com 2064 casos, nas duas versões da linguagem (3.12, a do CI, e 3.14), com resultado igual nas duas.

| Contra a 0.50.4 | develop | este head |
|---|---|---|
| bloqueio vira aviso | 10 | 0 |
| bloqueio vira erro interno | 10 | 0 |
| aviso ou silêncio vira erro interno | 158 | 0 |
| **soma** | **178** | **0** |

**A diferença entre 178 e 15 está explicada.** São duas causas, e nenhuma é defeito do conserto:
- **Critério:** o 178 soma as três linhas da tabela; só 20 são perda de bloqueio. O 15 do autor conta só a perda de bloqueio.
- **Conteúdos da grade:** a minha tem dois conteúdos que estouram a recursão (lista funda e objeto fundo) e dá 10 e 10. Sem o objeto fundo, dá 10 e 5, os 15 do autor. As sondas antigas não existem mais; que a grade delas tinha os dois é inferência, apoiada em as três parcelas saírem idênticas (10, 10 e 158).

## Ataques
**1. Marcador ilegível para virar "o Forge", onde a guarda só avisa: não dá ganho.**
- Com o marcador do projeto legível, ou com a prova do doutor num cache que a função lê, `e_o_forge` (`bin/forge-check:13545`) segue respondendo que não é o Forge.
- Na 3.12, em 28 de 450 casos a resposta passa de erro a "é o Forge". Todos exigem o manifesto do Forge, um marcador ilegível, nenhum marcador legível e nenhuma prova nos caches lidos. O nível da guarda é aviso antes e depois. Na 3.14 nada muda.
- Quem torna o marcador ilegível também pode apagá-lo, e apagar já dava a mesma resposta na 0.50.4. Vale igual para os outros chamadores de `e_o_forge`.

**2. Quebrar o git de `<P>` de propósito: não troca o bloqueio por aviso.**
- Cinco formas (sem `.git`, `.git` vazio, em laço, apontando para lugar inexistente e fora do UTF-8), com e sem marcador, vistas de 5 pastas: nenhuma perda. No caso fora do UTF-8, a develop avisava e o head bloqueia.
- **Autoria:** nesse caso o clone lê o registro de `<P>`, o mesmo que já lê na develop com o git de `<P>` são. É a pasta de controle, onde o hook grava, e não o registro do clone. A 0.50.4 lia o do clone; essa troca veio com o PR 1641, não com este. `autorias_do_publicar` escolhe o registro por outro caminho e não muda.
- O git ilegível do próprio clone dá aviso nas três versões. Não é porta deste PR, e a leitura de commits do `pr` levanta o mesmo erro ali.

**3. Cache inválido sozinho, de erro interno a aviso: não dá ganho.** Na 0.50.4, um cache com texto que não é JSON já dava o mesmo aviso, com a conferência seguindo. Quem grava o cache já tinha esse resultado por um caminho mais simples.

**4. Quinta entrada que levante erro com um cache válido ao lado: não achei.** Foram 15 conteúdos (entre eles números não finitos, tipos trocados, substituto solto, BOM, UTF-16, bytes nulos, dígitos de outro alfabeto, 4300 dígitos, chave repetida, 5 milhões de colchetes e texto de 20 MB) e 5 caches que não são arquivo comum (pasta, fila, link longo, laço e dispositivo nulo). Nenhum erro interno e nenhum bloqueio perdido. Pela leitura, o que ainda sobe até o veredito é o git da própria raiz (item 2).

**Os dois `except Exception` falham para o lado certo.** Em `comparar_com_o_cache_do_projeto`, o erro vira `erro` só daquele cache, nunca `ok`. Em `cache_vazio`, vira "não é vazio", que mantém a pasta como projeto.

**Aviso que some:** o A2 do parecer de review vale. Com marcador ilegível e sem prova nos caches lidos, um aviso vira silêncio na 3.12, igual a apagar o marcador. Não é bloqueio perdido.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **Rodado aqui:** as sondas, em pasta temporária, e `tests.test_vd3_sem_marca` (62 testes, OK na 3.14). A suíte inteira e a mutação ficam com o CI.
- **Não provado:** arquivo de cache grande a ponto de o sistema matar o processo. Nesse caso o comando morre sem aprovar nada. O prazo vencido do git e a falta de memória ficam com os testes do autor, com erro simulado.
- **Lacuna:** faltam no PATH as ferramentas de segredos, de dependências, de SAST e de workflow.

- ci: bfd7d9273d463044109eddf3c2406e2e3ac84a6b verde

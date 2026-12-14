---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: 858b1d66c5a40361806813eb9c69e0f0cda7c62e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049-erros-aviso-bytes-reais (PR 1470, E1.2079)

1.ª rodada, sobre o código do head 858b1d66 (o 0b9fce3c só soma os pareceres de review e QA; `git diff 858b1d66 HEAD -- bin tests` vazio).

- ci: 858b1d66c5a40361806813eb9c69e0f0cda7c62e verde

## Gatilhos
Gatilhos: controles do Forge (`bin/forge_erros.py`, módulo da guarda da retro de erros que o `scripts/promover-homolog.py:198` chama na promoção).

## Detalhe dos achados
Sem achado de segurança próprio. O defeito da troca do `len(texto.encode())` pelo `arq.stat().st_size` (bin/forge_erros.py:77) já está nos pareceres de review e QA (o stat pelo caminho depois do `ler()`) e não é repetido aqui. Abaixo, só a classificação do lado de segurança, pedida no brief.

**O stat que segue link fura o O_NOFOLLOW do `ler()`?** Não. O `ler()` (bin/forge_erros.py:45-56) continua abrindo com `O_NOFOLLOW`, conferindo `S_ISREG` no descritor e lendo pelo descritor; o texto analisado nunca vem do alvo de um link. O `stat()` da linha 77 segue link, mas só lê metadado (o tamanho), e só de um alvo diferente quando o caminho é trocado entre o `ler()` e o `stat()`. Link versionado no repositório não chega ao `stat()`: o `ler()` o recusa antes (linha 74, `continue`).

**Vazamento de informação?** Não explorável. Sonda local (função `ler` envolvida para trocar o pedido por link depois da leitura): com alvo de 950.000 bytes fora da pasta, o aviso imprime o tamanho do alvo; com o pedido crescendo para 2.000.014 bytes, imprime o tamanho novo. O que vaza é o tamanho de um arquivo que o próprio usuário já pode consultar, só acima de 900.000 bytes, no stderr desse mesmo usuário. Não há fronteira de privilégio atravessada: a raiz lida é a pasta de controle local (`~/.forge-contrib`, `scripts/promover-homolog.py:193`), e quem consegue trocar o arquivo nela no intervalo já escreve ali com a mesma conta.

**Negação de serviço?** Não explorável. Na mesma sonda, pedido apagado (ou trocado por link pendente) depois do `ler()` faz `erros_dos_pedidos` levantar `FileNotFoundError` (a base não levantava). Na promoção, a exceção cai no `except Exception` de `scripts/promover-homolog.py:199` e vira `parar`: falha fechada, sem passar a guarda. No `ao_anotar` (bin/forge_erros.py:222), a exceção interrompe a anotação antes da trava do quadro, sem gravar nada pela metade. Alvo FIFO não trava (o `stat` não abre o arquivo). Para disparar qualquer dos casos, o atacante precisa ser processo local da mesma conta escrevendo na pasta de controle numa janela de microssegundos; conteúdo vindo de PR ou de fork não ganha essa corrida. Por isso o lado de segurança não pede bloqueio; o defeito de comportamento segue bloqueante pelos pareceres de review e QA (`R-REVIEW`).

**Requisito para a correção (revalidação):** medir os bytes no mesmo descritor que o `ler()` abriu (os bytes lidos ou o `fstat` dele), sem novo acesso pelo caminho; manter `O_NOFOLLOW`, `O_NONBLOCK` e `S_ISREG`; não engolir exceção de forma que a guarda da promoção passe (a falha continua fechada). A volta de segurança lê só esse delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste-oráculo (EXT-1) não se aplica: a construção já estava entregue nesta rodada. Rodados: `python3 -m unittest tests.test_forge_erros.AvisoDeTamanho` (6 testes, OK) e a sonda local de troca do arquivo depois da leitura; suíte inteira pelo CI do 858b1d66. Varredura de segredos e de dependências não se aplica ao delta (uma linha de código, teste, mutantes e fragmento do changelog, sem dependência nova).

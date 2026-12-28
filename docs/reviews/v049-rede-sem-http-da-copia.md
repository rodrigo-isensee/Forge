---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, PR 1902 (E1.4219, revalidação da E1.4289)

## Achados
- A2 (recomendado) bin/forge_pareceres.py:54 · o padrão 10 de `http.retryAfter` é o da `master` do git; nas versões lançadas que têm a chave (lidas a 2.54.0 e a 2.56.1, a do CI) é 0. Só pesa se a cópia define a chave e o usuário liga a repetição. Usar 0 ou dizer no comentário de que versão vem o 10.

## Parecer
Aprovado, com um achado recomendado. Revalidação do parecer dado sobre f1a10286: lido só o delta até o head 8fb7ed7e (`forge-check parecer delta`), quatro arquivos no domínio do review. O que o parecer anterior concluiu sobre o resto do PR segue valendo.

afrouxamento real: não. Nenhuma chave da cópia passou a valer com o delta. A chave que só restringe, gravada sem valor na cópia, agora é reconhecida como restrição e segue valendo; a que o usuário grava sem valor passa a ligar a verificação, em vez de perdê-la. O aviso novo do `git_lido` só escreve no stderr, na falha, com a parte fixa do nome da chave e nunca o valor; o código e a saída devolvidos são os mesmos.

### O A1 fechou?
Fechou. O `por_escopo` distingue a chave sem valor da vazia e a repassa como `true`, como o git a lê. O caso do achado, refeito em servidor local: o usuário grava `sslVerify` sem valor, a cópia grava `false`, e o certificado não é da confiança dele. Nas quatro combinações de chave geral e chave por endereço, dos dois lados, o valor repassado é `true`, as três leituras falham e nenhum pedido chega ao servidor.

### As três chaves de repetição
Cabem no item. São numéricas como as de keep-alive, e o valor vazio no lugar delas derrubaria a leitura do mesmo modo; é uma linha de tabela, com caso no teste, que o CI (git 2.56) exercita. Os valores foram conferidos no código do git:

| Chave | Aqui | git 2.54.0 e 2.56.1 | `master` do git |
|---|---|---|---|
| `http.maxRetries` | 0 | 0 | 0 |
| `http.maxRetryTime` | 300 | 300 | 300 |
| `http.retryAfter` | 10 | 0 | 10 |

As três de keep-alive (`-1`) batem com o código do git em 2.53.0, 2.54.0, 2.56.1 e na `master`. A diferença do `retryAfter` (A2) não reprova: a repetição vem desligada, então o valor só é usado se o usuário a liga e não define a espera, e o efeito é esperar 10 s antes de repetir.

### Soma de linhas
102 linhas novas em `bin/` (24 removidas) contra a base 8ba91a49d, todas em `bin/forge_pareceres.py`; no delta, 23 novas e 10 removidas. Dentro do teto de 150, e segue um comportamento só.

### Observações sem achado
- `http.proactiveAuth` definida só na cópia ainda faz a leitura falhar, com o aviso. Falha fechada, já prevista no comentário da tabela de padrões e anterior ao delta.
- O repasse global do `git_lido` (`config_repassada`, fora do delta) ainda entrega vazia a chave booleana sem valor. Das chaves de http que ele repassa, só a que pede a senha do certificado do proxy é booleana; não toca a verificação do TLS.

### Provas
- `python3 -m unittest tests.test_rede_sem_http_da_copia`: 14 testes, `OK` (git 2.53).
- Sondas em pasta temporária, com servidores e repositórios locais: o caso do A1 e doze chaves de http definidas só na cópia (onze seguem; a outra é a da primeira observação).
- A suíte e a mutação são as do CI do head, verdes; não rodadas aqui. As quatro guardas do delta têm mutante declarado em `tests/mutantes/v049-rede-sem-http-da-copia-3.json`.

- ci: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad verde
